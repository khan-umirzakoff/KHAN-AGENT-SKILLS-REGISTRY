# AGENT-SKILLS-REGISTRY

Lean, 2026-grade global rules, curated UI catalog, MCP profiles, and anti-rot tooling for **Claude Code**, **Codex**, and **Antigravity / Gemini**.

> **Public-safe repo:** Never put API keys, tokens, `.env` values, or private hostnames here. Machine-specific MCP profiles with secrets live outside git in `~/.config/khan-agent-profiles/` (`chmod 700`).

## Layout

```text
global/
  rules/           # core.md + per-agent adapters (claude.md, codex.md, gemini.md)
  claude/sync.sh   # Timer bridge (launchd on the Mac, systemd on Ubuntu), every 30 min: git pull, machine care, the agents' keys through `bin/sync-keys.sh` (encrypted, in a private repository), MCP launch flags and keys back to the manifest and retired servers removed in Claude, Codex and Antigravity, then bin/sync.sh
  linux/           # systemd user timer for Ubuntu
  hooks/           # Deterministic guards: destructive commands, guides not opened yet, a new file nothing was looked up for (PreToolUse), file size 600/1000 (PostToolUse)
  skills-manifest.json   # Every skill, plugin, MCP server, setting and hook in use
templates/         # Drop-in catalogs & starters: UI-CATALOG.md, UI-LINKS.md (every UI site, by tier), BACKEND-CATALOG.md, STACK-HUB.md, components.json, SPEC.md, project-AGENTS.md
stacks/            # Stack playbooks: web-consumer, mobile-expo, backend-api, cloudflare
profiles/          # Public docs for per-project MCP profiles
bin/
  setup-machine.py # Brings a new machine to the manifest (plan by default, --apply to run)
  sync.sh          # Renders & syncs global rules to Claude, Codex, and Antigravity
  init-project.sh  # Bootstraps a repo with templates + optional MCP profiles
  doctor.sh        # Anti-rot audit: skills updates, registry health, MCP bloat, Code Mode flags
  machine-care.sh  # Run by the sync timer: per-machine test/build worker limits from cores and memory; weekly prune of rebuildable caches
  catalog-usage.py # Fills the `Used` column of UI-CATALOG.md from our projects (--write to save)
```

## New machine

```bash
git clone https://github.com/khan-umirzakoff/KHAN-AGENT-SKILLS-REGISTRY ~/Projects/AGENT-SKILLS-REGISTRY
~/Projects/AGENT-SKILLS-REGISTRY/bin/setup-machine.py          # prints the plan and what is missing
~/Projects/AGENT-SKILLS-REGISTRY/bin/setup-machine.py --apply  # skills, plugins, MCP servers, settings, hooks, timer, rules
```

Giving this setup to another person: send the repo link and have their agent follow [`INSTALL.md`](INSTALL.md).


`global/skills-manifest.json` is the single list of every skill, plugin, MCP server, setting and hook in use; the script only installs what that file names. Sign-ins and secrets are never automated: the script lists them at the end.

## Quick Commands

```bash
# Sync global rules to Claude Code, Codex, and Antigravity
~/Projects/AGENT-SKILLS-REGISTRY/bin/sync.sh

# Bootstrap a new consumer web repo (with optional MCP profiles)
~/Projects/AGENT-SKILLS-REGISTRY/bin/init-project.sh /path/to/repo --stack web --profile coolify,design

# Run monthly/weekly anti-rot check
~/Projects/AGENT-SKILLS-REGISTRY/bin/doctor.sh

# Ubuntu once: case-sensitive ~/Projects link + 30-minute pull & render timer (the Mac uses launchd)
ln -s PROJECTS ~/Projects
systemctl --user link ~/Projects/AGENT-SKILLS-REGISTRY/global/linux/agent-registry-sync.{service,timer}
systemctl --user enable --now agent-registry-sync.timer
```

## How the pieces fit

- **Ponytail** (`ponytail@ponytail`, native in Claude Code and Codex) keeps changes small. It is **never hand-edited**, so plugin updates cannot overwrite anything; the line between "small helper" and "use a library" lives in `global/rules/core.md`.
- **Search first** is taken from ECC's `search-first` workflow (adopt → extend → compose → build, honest search), rewritten into a few lines of `core.md`. ECC itself stays out of the global setup because it adds about 50k always-on tokens.
- **Rules are few on purpose.** Long instruction files cost tokens on every task and bury the lines that matter; hard limits go into `global/hooks/` instead of prose.
