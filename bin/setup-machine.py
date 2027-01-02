#!/usr/bin/env python3
"""Brings a machine to the setup in global/skills-manifest.json: skills, plugins, MCP servers,
settings, hooks, the sync timer and the rendered rules. Idempotent. Prints the plan by default;
pass --apply to run it. Secrets and sign-ins are never automated: they are listed at the end."""
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path

from mcp_key import key_value

ROOT = Path(__file__).resolve().parent.parent
HOME = Path.home()
APPLY = "--apply" in sys.argv
M = json.loads((ROOT / "global/skills-manifest.json").read_text())
todo, manual = [], list(M.get("manualSteps", []))


def read_json(path):
    try:
        return json.loads(path.read_text())
    except Exception:
        return {}


def step(label, cmd=None, fn=None):
    """Queue one change; with --apply run it and keep going if it fails."""
    todo.append(label)
    print(f"{'RUN ' if APPLY else 'PLAN'}  {label}")
    if not APPLY:
        return
    try:
        if cmd:
            subprocess.run(cmd, check=True)
        else:
            fn()
    except Exception as e:
        print(f"FAIL  {label}: {e}")
        manual.append(f"Failed, do by hand: {label}")


def have(tool):
    return shutil.which(tool) is not None


# Antigravity and the agy CLI share one MCP file (~/.gemini/antigravity/mcp_config.json links here).
AG_MCP = HOME / ".gemini/config/mcp_config.json"


def write_ag_server(name, command, args):
    """Antigravity is a desktop app without the shell's PATH, so it gets the command's full path."""
    data = read_json(AG_MCP)
    data.setdefault("mcpServers", {}).setdefault(name, {}).update(
        command=shutil.which(command) or command, args=args)
    AG_MCP.write_text(json.dumps(data, indent=2) + "\n")


def env_flags(s):
    return [f"--env={k}={v}" for k, v in s.get("env", {}).items()]


def update_args(agent, s):
    """An installed server whose arguments drifted from the manifest gets the manifest's (e.g. new flags)."""
    want = s["command"][1:]
    name = s["name"]
    if agent == "antigravity":
        installed = read_json(AG_MCP).get("mcpServers", {}).get(name, {})
        if "args" not in installed or installed["args"] == want:
            return
        step(f"antigravity mcp {name}: update args", fn=lambda: write_ag_server(name, s["command"][0], want))
        return
    if agent == "claude":
        installed = read_json(HOME / ".claude.json").get("mcpServers", {}).get(name, {})
        # Only servers installed as a command; one set up by URL is left alone.
        if "args" not in installed or installed["args"] == want:
            return
        step(f"claude mcp {name}: update args", fn=lambda: [
            subprocess.run(["claude", "mcp", "remove", "-s", "user", name], check=True),
            subprocess.run(["claude", "mcp", "add", "-s", "user", name, *env_flags(s), "--", s["command"][0], *want], check=True)])
        return
    # Codex: rewrite only the args line, so per-tool approvals under the server stay.
    path = HOME / ".codex/config.toml"
    codex_cfg = path.read_text() if path.exists() else ""
    block = re.search(rf"^\[mcp_servers\.{re.escape(name)}\]\n(?:(?!^\[).*\n)*", codex_cfg, re.M)
    line = "args = " + json.dumps(want)
    if not block or not re.search(r"^args = ", block.group(0), re.M) or line in block.group(0):
        return
    step(f"codex mcp {name}: update args", fn=lambda: path.write_text(codex_cfg.replace(
        block.group(0), re.sub(r"^args = .*$", line, block.group(0), count=1, flags=re.M))))


def update_key(k):
    """An installed server gets the key its file holds (bin/sync-keys.sh brings the file), in every agent."""
    name, header = k["name"], k["header"]
    value = key_value(k)
    if not value:
        return

    # Claude Code asks bin/mcp_key.py at each connection, so its settings hold no key and need no later update.
    claude = read_json(HOME / ".claude.json").get("mcpServers", {}).get(name, {})
    if header in claude.get("headers", {}):
        rest = {h: v for h, v in claude["headers"].items() if h != header}
        entry = {x: v for x, v in claude.items() if x != "headers"}
        entry |= {"headers": rest} if rest else {}
        entry["headersHelper"] = f"{ROOT / 'bin/mcp_key.py'} {name}"
        step(f"claude mcp {name}: key from its file", fn=lambda: [
            subprocess.run(["claude", "mcp", "remove", "-s", "user", name], check=True),
            subprocess.run(["claude", "mcp", "add-json", "-s", "user", name, json.dumps(entry)], check=True)])

    codex_path = HOME / ".codex/config.toml"
    codex = codex_path.read_text() if codex_path.exists() else ""
    line = re.compile(rf'(^\[mcp_servers\.{re.escape(name)}\.http_headers\]\n(?:(?!^\[).*\n)*?"?{re.escape(header)}"? = )(".*")', re.M)
    found = line.search(codex)
    if found and found.group(2) != json.dumps(value):
        step(f"codex mcp {name}: new key", fn=lambda: codex_path.write_text(
            codex[:found.start(2)] + json.dumps(value) + codex[found.end(2):]))

    if read_json(AG_MCP).get("mcpServers", {}).get(name, {}).get("headers", {}).get(header, value) != value:
        def ag_key():
            data = read_json(AG_MCP)
            data["mcpServers"][name]["headers"][header] = value
            AG_MCP.write_text(json.dumps(data, indent=2) + "\n")
        step(f"antigravity mcp {name}: new key", fn=ag_key)


def attach_profiles():
    """The manifest's globalProfiles reach Claude Code and Codex once the synced keys bring their files here."""
    for profile in M.get("globalProfiles", []):
        path = HOME / f".config/khan-agent-profiles/{profile}.mcp.json"
        for name, entry in read_json(path).get("mcpServers", {}).items():
            if have("claude") and name not in read_json(HOME / ".claude.json").get("mcpServers", {}):
                step(f"claude mcp {name}", ["claude", "mcp", "add-json", "-s", "user", name, json.dumps(entry)])
            config = HOME / ".codex/config.toml"
            text = config.read_text() if config.exists() else ""
            if have("codex") and f"[mcp_servers.{name}]" not in text:
                block = (f"\n[mcp_servers.{name}]\nurl = {json.dumps(entry['url'])}\n"
                         f"http_headers_helper = {json.dumps(entry['headersHelper'])}\n")
                step(f"codex mcp {name}", fn=lambda config=config, text=text, block=block: [
                    config.parent.mkdir(exist_ok=True), config.write_text(text.rstrip("\n") + "\n" + block)])


def retire_servers():
    """Servers in the manifest's retiredMcp leave every agent's config, and their tool is uninstalled."""
    for r in M.get("retiredMcp", []):
        name = r["name"]
        if name in read_json(HOME / ".claude.json").get("mcpServers", {}):
            step(f"claude mcp {name}: remove (retired)", ["claude", "mcp", "remove", "-s", "user", name])
        codex_path = HOME / ".codex/config.toml"
        if have("codex") and codex_path.exists() and f"[mcp_servers.{name}]" in codex_path.read_text():
            step(f"codex mcp {name}: remove (retired)", ["codex", "mcp", "remove", name])
        if name in read_json(AG_MCP).get("mcpServers", {}):
            def drop(name=name):
                data = read_json(AG_MCP)
                data["mcpServers"].pop(name, None)
                AG_MCP.write_text(json.dumps(data, indent=2) + "\n")
            step(f"antigravity mcp {name}: remove (retired)", fn=drop)
        if r.get("uninstall") and have(r.get("bin", name)):
            step(f"uninstall {name} (retired)", r["uninstall"].split())


def install_skills():
    """Installs the manifest's global skills this machine lacks (vercel-labs/skills CLI), grouped by source repo."""
    installed = {p.name for d in (".agents/skills", ".claude/skills") for p in (HOME / d).glob("*") if p.exists()}
    by_source = {}
    for s in M["globalSkills"]:
        if s["name"] in installed:
            continue
        if "/" in s["source"] and ":" not in s["source"]:
            by_source.setdefault(s["source"], []).append(s["name"])
        else:
            manual.append(f"Skill {s['name']} ({s['source']}): {s.get('note', 'install by hand')}")
    for source, names in by_source.items():
        cmd = ["npx", "-y", "skills", "add", source, "-g", "-y"]
        for n in names:
            cmd += ["-s", n]
        # The timer waits for this: a hung download must not hold up the rules.
        step(f"skills from {source}: {', '.join(names)}",
             fn=lambda cmd=cmd: subprocess.run(cmd, check=True, timeout=300, stdin=subprocess.DEVNULL))


# The sync timer runs only this part (`--mcp-args --apply`), so new flags, retirements and new skills reach every
# machine without a full setup.
if "--mcp-args" in sys.argv:
    install_skills()
    retire_servers()
    attach_profiles()
    for k in M.get("mcpKeys", []):
        update_key(k)
    for srv in M["mcp"]:
        if "command" not in srv:
            continue
        for agent in srv["agents"]:
            if agent == "claude" and srv["name"] in read_json(HOME / ".claude.json").get("mcpServers", {}):
                update_args(agent, srv)
            elif agent == "codex" and have("codex"):
                update_args(agent, srv)
            elif agent == "antigravity" and AG_MCP.exists():
                update_args(agent, srv)
    sys.exit(0)

# 1. Prerequisites: reported, never installed for you
missing = [t for t in M["prerequisites"] if not have(t)]
for t in missing:
    print(f"MISSING  {t}: {M['prerequisites'][t]}")
if not have("claude") or not have("node"):
    sys.exit("Install the missing tools above, then run this again.")

# 2. agent-init, add-gates, apm, codex-review, coolify-on, heavy-slot, obs-connect and relay-deploy commands
for name, script in (("agent-init", "init-project.sh"), ("codex-review", "codex-review.py"), ("obs-connect", "obs-connect.py"),
                     ("relay-deploy", "relay-deploy.py"), ("add-gates", "add-gates.sh"), ("apm", "apm.sh"),
                     ("heavy-slot", "heavy-slot.py"), ("coolify-on", "coolify-on.py")):
    link, target = HOME / ".local/bin" / name, ROOT / "bin" / script
    if not link.exists():  # also true for a dangling link, which is replaced
        def make_link(link=link, target=target):
            link.parent.mkdir(parents=True, exist_ok=True)
            if link.is_symlink():
                link.unlink()
            link.symlink_to(target)
        step(f"link {link} -> {target}", fn=make_link)

# The official Coolify CLI, which coolify-on runs.
if not have("coolify"):
    step("install the Coolify CLI", ["brew", "install", "coollabsio/coolify-cli/coolify-cli"] if platform.system() == "Darwin" else
         ["bash", "-c", "curl -fsSL https://raw.githubusercontent.com/coollabsio/coolify-cli/main/scripts/install.sh | bash -s -- --user"])

# 3. Global skills
install_skills()

# 4. Claude Code: marketplaces, plugins, settings, hooks, MCP servers
C = M["claude"]
known = read_json(HOME / ".claude/plugins/known_marketplaces.json")
for name, source in C["marketplaces"].items():
    if name not in known and source != "private":
        step(f"claude marketplace {name}", ["claude", "plugin", "marketplace", "add", source])
plugins = read_json(HOME / ".claude/plugins/installed_plugins.json").get("plugins", {})
for p in C["plugins"]:
    if p["id"] not in plugins and not p.get("private"):
        step(f"claude plugin {p['id']}", ["claude", "plugin", "install", p["id"], "--scope", "user"])

settings_path = HOME / ".claude/settings.json"
settings = read_json(settings_path)
before = json.dumps(settings, sort_keys=True)
deny = settings.setdefault("permissions", {}).setdefault("deny", [])
deny += [d for d in C["settings"]["deny"] if d not in deny]
# Third-party marketplaces do not update on their own unless autoUpdate is set (Claude Code default: off)
known_mkt = settings.setdefault("extraKnownMarketplaces", {})
for name, source in C["marketplaces"].items():
    if source == "private" and name not in known_mkt:
        continue
    src = {"source": "git", "url": source} if "://" in source else {"source": "github", "repo": source}
    known_mkt.setdefault(name, {"source": src})["autoUpdate"] = True
for k, v in C["settings"]["env"].items():
    settings.setdefault("env", {}).setdefault(k, v)
settings["outputStyle"] = C["settings"]["outputStyle"]
for event, groups in list(settings.get("hooks", {}).items()):  # a hook this registry no longer has
    groups[:] = [g for g in groups if not any("AGENT-SKILLS-REGISTRY/global/hooks/" in x.get("command", "")
                 and not (ROOT / "global/hooks" / Path(x["command"].strip('"')).name).exists() for x in g.get("hooks", []))]
    if not groups:
        del settings["hooks"][event]
for h in C["hooks"]:
    script = str(ROOT / h["script"])
    groups = settings.setdefault("hooks", {}).setdefault(h["event"], [])
    ours = [g for g in groups for x in g.get("hooks", []) if Path(x.get("command", "").strip('"')).name == Path(script).name]
    if len(ours) != 1 or ours[0].get("matcher") != h["matcher"]:  # missing, there twice, or with an old matcher
        groups[:] = [g for g in groups if g not in ours]
        groups.append({"matcher": h["matcher"], "hooks": [{"type": "command", "command": script}]})
if json.dumps(settings, sort_keys=True) != before:
    def write_settings():
        if settings_path.exists():
            shutil.copy(settings_path, settings_path.with_suffix(".json.bak-setup"))
        settings_path.parent.mkdir(parents=True, exist_ok=True)
        settings_path.write_text(json.dumps(settings, indent=2) + "\n")
    step("claude settings: deny built-in WebSearch, Tool Search + Code Mode flags, output style, registry hooks", fn=write_settings)

claude_mcp = read_json(HOME / ".claude.json").get("mcpServers", {})

codex_cfg = (HOME / ".codex/config.toml").read_text() if (HOME / ".codex/config.toml").exists() else ""
for s in M["mcp"]:
    for agent in s["agents"]:
        if agent == "codex" and not have("codex"):
            continue
        if agent == "antigravity":
            if not AG_MCP.parent.exists():
                continue
            if s["name"] in read_json(AG_MCP).get("mcpServers", {}):
                if "command" in s:
                    update_args(agent, s)
                continue
            if "manual" in s:
                manual.append(f"MCP {s['name']} ({agent}): {s['manual']}")
                continue
            if s.get("install") and not have(s["command"][0]):
                step(f"install {s['command'][0]}", s["install"].split())
            want = s["command"][1:]
            step(f"antigravity mcp {s['name']}",
                 fn=lambda s=s, want=want: write_ag_server(s["name"], s["command"][0], want))
            continue
        present = s["name"] in claude_mcp if agent == "claude" else f"[mcp_servers.{s['name']}]" in codex_cfg
        if present:
            if "command" in s:
                update_args(agent, s)
            continue
        if "manual" in s:
            manual.append(f"MCP {s['name']} ({agent}): {s['manual']}")
            continue
        if s.get("install") and not have(s["command"][0]):
            step(f"install {s['command'][0]}", s["install"].split())
        if agent == "claude" and "url" in s:
            cmd = ["claude", "mcp", "add", "-s", "user", "-t", "http", s["name"], s["url"]]
        elif agent == "claude":
            cmd = ["claude", "mcp", "add", "-s", "user", s["name"], *env_flags(s), "--"] + s["command"]
        elif "url" in s:
            cmd = ["codex", "mcp", "add", s["name"], "--url", s["url"]]
        else:
            cmd = ["codex", "mcp", "add", s["name"], *env_flags(s), "--"] + s["command"]
        step(f"{agent} mcp {s['name']}", cmd)
retire_servers()
attach_profiles()

# 5. Codex: marketplace, plugin, hooks
if have("codex"):
    X = M["codex"]
    for name, source in X["marketplaces"].items():
        if f"[marketplaces.{name}]" not in codex_cfg:
            step(f"codex marketplace {name}", ["codex", "plugin", "marketplace", "add", source])
    for p in X["plugins"]:
        if f'[plugins."{p["id"]}"]' not in codex_cfg:
            step(f"codex plugin {p['id']}", ["codex", "plugin", "add", p["id"]])
    hooks_path = HOME / ".codex/hooks.json"
    hooks = read_json(hooks_path)
    changed = False
    for h in X["hooks"]:
        script = str(ROOT / h["script"])
        groups = hooks.setdefault("hooks", {}).setdefault(h["event"], [])
        if not any(Path(x.get("command", "")).name == Path(script).name for g in groups for x in g.get("hooks", [])):
            groups.append({"matcher": h["matcher"], "hooks": [{"type": "command", "command": script, "timeout": 10}]})
            changed = True
    if changed:
        step("codex hooks.json: file-size guard (trust it once in /hooks)",
             fn=lambda: hooks_path.write_text(json.dumps(hooks, indent=2) + "\n"))

# 6. Pull-and-render timer, every 30 minutes (only for a git checkout: a zip copy has nothing to pull)
sync = ROOT / "global/claude/sync.sh"
if not (ROOT / ".git").exists():
    pass
elif platform.system() == "Darwin":
    plist = HOME / "Library/LaunchAgents/com.khan.global-claude-sync.plist"
    if not plist.exists():
        body = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>com.khan.global-claude-sync</string>
  <key>ProgramArguments</key><array><string>/bin/bash</string><string>{sync}</string></array>
  <key>WatchPaths</key><array><string>{HOME}/.claude/CLAUDE.md</string></array>
  <key>StartInterval</key><integer>1800</integer>
  <key>RunAtLoad</key><true/>
  <key>StandardOutPath</key><string>{HOME}/.claude/.global-claude-sync.log</string>
  <key>StandardErrorPath</key><string>{HOME}/.claude/.global-claude-sync.log</string>
</dict></plist>
"""
        def install_plist():
            plist.parent.mkdir(parents=True, exist_ok=True)
            plist.write_text(body)
            subprocess.run(["launchctl", "bootstrap", f"gui/{os.getuid()}", str(plist)], check=True)
        step("launchd timer com.khan.global-claude-sync", fn=install_plist)
elif have("systemctl"):
    unit = HOME / ".config/systemd/user/agent-registry-sync.timer"
    if not unit.exists():
        def install_timer():
            linux = ROOT / "global/linux"
            subprocess.run(["systemctl", "--user", "link", str(linux / "agent-registry-sync.service"),
                            str(linux / "agent-registry-sync.timer")], check=True)
            subprocess.run(["systemctl", "--user", "enable", "--now", "agent-registry-sync.timer"], check=True)
        step("systemd timer agent-registry-sync", fn=install_timer)

# 7. Render the rules into every agent (sync.sh only writes files whose content changed)
if APPLY:
    subprocess.run([str(ROOT / "bin/sync.sh")], check=False)

print(f"\n{len(todo)} step(s) {'run' if APPLY else 'planned; re-run with --apply to make them'}.")
if not todo and len(manual) == len(M.get("manualSteps", [])):
    print("This machine matches the manifest.")
elif manual:
    print("\nBy hand (sign-ins and secrets are never automated):")
    for line in manual:
        print(f"  - {line}")
