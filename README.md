# AGENT-SKILLS-REGISTRY

Lean, 2026-grade global rules, curated UI catalog, MCP profiles, and anti-rot tooling for **Claude Code**, **Codex**, and **Antigravity / Gemini**.

> **Public-safe repo:** Never put API keys, tokens, `.env` values, or private hostnames here. Machine-specific MCP profiles with secrets live outside git in `~/.config/khan-agent-profiles/` (`chmod 700`).

## Layout

```text
global/
  rules/           # core.md + per-agent adapters (claude.md, codex.md, gemini.md)
  claude/sync.sh   # Timer bridge (launchd on the Mac, systemd on Ubuntu): git pull, then bin/sync.sh
  linux/           # systemd user timer for Ubuntu
  hooks/           # Deterministic shell guards
  skills-manifest.json
templates/         # Drop-in catalogs & starters: DESIGN.md, UI-CATALOG.md, BACKEND-CATALOG.md, STACK-HUB.md, components.json, SPEC.md, project-AGENTS.md
stacks/            # Stack playbooks: web-consumer, mobile-expo, backend-api, cloudflare
profiles/          # Public docs for per-project MCP profiles
bin/
  sync.sh          # Renders & syncs global rules to Claude, Codex, and Antigravity
  init-project.sh  # Bootstraps a repo with templates + optional MCP profiles
  doctor.sh        # Anti-rot audit: skills updates, registry health, MCP bloat, Code Mode flags
```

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

## Ponytail Compatibility Note

`ponytail@ponytail` is installed natively in Claude Code and Codex and is **never hand-edited** so plugin updates never overwrite customizations. Its UI/dependency scope override lives permanently in `global/rules/core.md`.
