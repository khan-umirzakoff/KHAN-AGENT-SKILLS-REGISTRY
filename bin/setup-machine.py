#!/usr/bin/env python3
"""Brings a machine to the setup in global/skills-manifest.json: skills, plugins, MCP servers,
settings, hooks, the sync timer and the rendered rules. Idempotent. Prints the plan by default;
pass --apply to run it. Secrets and sign-ins are never automated: they are listed at the end."""
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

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


# 1. Prerequisites: reported, never installed for you
missing = [t for t in M["prerequisites"] if not have(t)]
for t in missing:
    print(f"MISSING  {t}: {M['prerequisites'][t]}")
if not have("claude") or not have("node"):
    sys.exit("Install the missing tools above, then run this again.")

# 2. agent-init, codex-review, obs-connect and relay-deploy commands
for name, script in (("agent-init", "init-project.sh"), ("codex-review", "codex-review.py"), ("obs-connect", "obs-connect.py"),
                     ("relay-deploy", "relay-deploy.py")):
    link, target = HOME / ".local/bin" / name, ROOT / "bin" / script
    if not link.exists():  # also true for a dangling link, which is replaced
        def make_link(link=link, target=target):
            link.parent.mkdir(parents=True, exist_ok=True)
            if link.is_symlink():
                link.unlink()
            link.symlink_to(target)
        step(f"link {link} -> {target}", fn=make_link)

# 3. Global skills (vercel-labs/skills CLI), grouped by source repo
installed = {p.name for d in (".agents/skills", ".claude/skills") for p in (HOME / d).glob("*")}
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
    step(f"skills from {source}: {', '.join(names)}", cmd)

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
for h in C["hooks"]:
    script = str(ROOT / h["script"])
    groups = settings.setdefault("hooks", {}).setdefault(h["event"], [])
    if not any(Path(x.get("command", "")).name == Path(script).name for g in groups for x in g.get("hooks", [])):
        groups.append({"matcher": h["matcher"], "hooks": [{"type": "command", "command": script}]})
if json.dumps(settings, sort_keys=True) != before:
    def write_settings():
        if settings_path.exists():
            shutil.copy(settings_path, settings_path.with_suffix(".json.bak-setup"))
        settings_path.parent.mkdir(parents=True, exist_ok=True)
        settings_path.write_text(json.dumps(settings, indent=2) + "\n")
    step("claude settings: deny built-in WebSearch, Tool Search + Code Mode flags, registry hooks", fn=write_settings)

claude_mcp = read_json(HOME / ".claude.json").get("mcpServers", {})
codex_cfg = (HOME / ".codex/config.toml").read_text() if (HOME / ".codex/config.toml").exists() else ""
for s in M["mcp"]:
    for agent in s["agents"]:
        if agent == "codex" and not have("codex"):
            continue
        present = s["name"] in claude_mcp if agent == "claude" else f"[mcp_servers.{s['name']}]" in codex_cfg
        if present:
            continue
        if "manual" in s:
            manual.append(f"MCP {s['name']} ({agent}): {s['manual']}")
            continue
        if s.get("install") and not have(s["command"][0]):
            step(f"install {s['command'][0]}", s["install"].split())
        if agent == "claude" and "url" in s:
            cmd = ["claude", "mcp", "add", "-s", "user", "-t", "http", s["name"], s["url"]]
        elif agent == "claude":
            cmd = ["claude", "mcp", "add", "-s", "user", s["name"], "--"] + s["command"]
        elif "url" in s:
            cmd = ["codex", "mcp", "add", s["name"], "--url", s["url"]]
        else:
            cmd = ["codex", "mcp", "add", s["name"], "--"] + s["command"]
        cmd = [c.replace("{agent}", "claude-code" if agent == "claude" else "codex") for c in cmd]
        step(f"{agent} mcp {s['name']}", cmd)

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
