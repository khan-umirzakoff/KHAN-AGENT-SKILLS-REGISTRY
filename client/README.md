# Agent setup

A working setup for coding agents: short global rules, design and web skills, a few plugins and MCP servers, two guard hooks, library catalogs and project starters. It is built for **Claude Code**; Codex and Antigravity/Gemini get the same rules where they are installed.

This file is written for your agent. Tell it: "Read `README.md` in `~/Projects/AGENT-SKILLS-REGISTRY` and install it. Show me the plan first."

## 1. Put the folder at `~/Projects/AGENT-SKILLS-REGISTRY`

Unzip into `~/Projects` (on Linux the names are case-sensitive). The rules tell agents to look for the catalogs at this exact path.

## 2. Plan, show, apply

```bash
~/Projects/AGENT-SKILLS-REGISTRY/bin/setup-machine.py
```

It prints the plan and changes nothing. Claude Code and Node are required; the Codex parts are skipped when Codex is not installed. Before your human says yes, tell them what `--apply` changes on the whole machine:

- **Global rules are replaced:** `~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`, `~/.gemini/GEMINI.md`. A file of their own is kept once as `<file>.before-registry`; move what they want to keep into `global/rules/local.md` (step 4).
- **`~/.claude/settings.json`:** the built-in WebSearch is denied (Exa replaces it), two flags and two hooks are added. The old file is kept as `settings.json.bak-setup`.
- **Skills, plugins and MCP servers** are installed for every project (user scope). They come from their authors' public repositories and update from there.

```bash
~/Projects/AGENT-SKILLS-REGISTRY/bin/setup-machine.py --apply
```

## 3. By hand

- Sign in: `claude`, `gh auth login`, `codex login` if Codex is used.
- In Claude Code run `/mcp` and authorise `exa`. Until then the agent has **no web search**, because the built-in one is denied.
- Optional: the `serper` backup search needs your own API key (the script prints how).
- `agent-init` is linked into `~/.local/bin`: make sure that folder is on `PATH`.

## 4. Your own rules

Write them in `global/rules/local.md` (create it), then run `bin/sync.sh`. They are added after the shipped rules in every agent, and an update never overwrites that file. Typical first lines: the language to reply in, your production branch, tools you do not use.

Do not edit the other files in `global/rules/`: the next version replaces them.

## 5. Check

Run `bin/setup-machine.py` again: it must print `0 step(s) planned`. Then open a new agent session.

## Updating

A new version comes as a new zip. Unzip it over this folder, then run `bin/setup-machine.py --apply` again. `global/rules/local.md` stays as it is.

## How agents find things afterwards

- **Rules:** rendered into each agent's own global file, which the agent loads in every session. Nothing else has to point at this folder.
- **Libraries:** the rules say "search first": the project's catalogs, else `templates/` here, then live docs and the web. The `Used` numbers in `templates/UI-CATALOG.md` count the author's projects; `bin/catalog-usage.py --write` recounts from the folders next to this one.
- **Skills:** the agent sees every installed skill's one-line description and loads the skill when a task matches. Extra ones are installed per project (`templates/STACK-HUB.md`).
- **New project:** `agent-init . --stack web` copies the starter `AGENTS.md`, `SPEC.md` and the catalogs into it.
