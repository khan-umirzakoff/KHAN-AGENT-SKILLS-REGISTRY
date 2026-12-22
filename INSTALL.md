# Install this setup on someone else's machine

For the agent of a person who received this repo from its owner. Follow the steps in order and show the plan (step 3) to your human before applying it.

**You get:** global rules for Claude Code, Codex and Antigravity/Gemini; design and web skills; the Ponytail, Codex and Exa plugins; MCP servers for docs, UI registries, browser checks and code navigation; two guard hooks; UI and backend library catalogs; project starters (`agent-init`).

**You do not get** (private to the owner; ignore these lines in the script's "By hand" list): the MCP profiles with secrets in `~/.config/khan-agent-profiles/`, the `buzzi-security` plugin, the app-managed skills, `crosstalk`.

## 1. Follow or fork: ask your human

| Way | What it means |
| --- | --- |
| **Fork** (recommended) | Fork on GitHub and clone the fork. The rules are yours to edit; you take the owner's updates when you choose (`git fetch upstream && git merge upstream/main`). |
| **Follow** | Clone the owner's repo. A timer pulls it every 30 minutes, so every future rule edit by the owner reaches your agents unreviewed, and edits of your own sooner or later block the pull. |
| **Zip, no git** | Works: no timer is installed and nothing ever updates. |

## 2. Put it at `~/Projects/AGENT-SKILLS-REGISTRY`

The scripts run from any folder, but the rules tell agents to look for the catalogs at this exact path (on Linux the name is case-sensitive).

```bash
git clone https://github.com/<your-fork-or-khan-umirzakoff>/KHAN-AGENT-SKILLS-REGISTRY ~/Projects/AGENT-SKILLS-REGISTRY
```

## 3. Plan, show, apply

```bash
~/Projects/AGENT-SKILLS-REGISTRY/bin/setup-machine.py
```

It prints the plan and changes nothing. Claude Code and Node are required; the Codex parts are skipped when Codex is not installed. Before your human says yes, tell them what `--apply` changes on the whole machine:

- **Global rules are replaced:** `~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`, `~/.gemini/GEMINI.md`. A file of their own is kept once as `<file>.before-registry`; move what they want to keep into `global/rules/core.md`.
- **`~/.claude/settings.json`:** the built-in WebSearch is denied (Exa replaces it), two flags and two hooks are added. The old file is kept as `settings.json.bak-setup`.
- **Skills, plugins and MCP servers** are installed for every project (user scope).
- **A timer** every 30 minutes pulls this repo, re-renders the rules and installs any global skill newly listed in `global/skills-manifest.json`.

```bash
~/Projects/AGENT-SKILLS-REGISTRY/bin/setup-machine.py --apply
```

## 4. By hand

- Sign in: `claude`, `gh auth login`, `codex login` if Codex is used.
- In Claude Code run `/mcp` and authorise `exa`. Until then the agent has **no web search**, because the built-in one is denied.
- Optional: the `serper` backup search needs your own API key (the script prints how).
- `agent-init` and `apm` (pinned through `uvx`) are linked into `~/.local/bin`: make sure that folder is on `PATH`.

## 5. Make it yours (fork only)

Edit `global/rules/*.md`, then run `bin/sync.sh`. Lines written for the owner:

- `core.md`, last line: the reply language (Uzbek).
- `claude.md`: the model table, Codex through ChatGPT Plus, Antigravity (`agy`). Delete what you do not have.
- `templates/project-AGENTS.md`: says "reply in Uzbek" and links the owner's repo.
- `profiles/README.md`: the owner's servers. Your own profiles go in `~/.config/khan-agent-profiles/<name>.mcp.json`.
- `templates/UI-CATALOG.md`: the `Used` numbers count the owner's projects; `bin/catalog-usage.py --write` recounts from the folders next to this repo.

## 6. Check

Run `bin/setup-machine.py` again: it must print `0 step(s) planned`. Then `bin/doctor.sh`, and open a new agent session.

## How agents find things afterwards

- **Rules:** rendered into each agent's own global file, which the agent loads in every session. Nothing else has to point at this folder.
- **Libraries:** the rules say "search first": the project's catalogs, else `templates/` here, then live docs and the web.
- **Skills:** the agent sees every installed skill's one-line description and loads the skill when a task matches. Extra ones are installed per project (`templates/STACK-HUB.md`).
- **New project:** `agent-init . --stack web` copies the starter `AGENTS.md`, `SPEC.md` and the catalogs into it and writes `apm.yml`; add the project's skills and keyless MCP servers with `apm install`.
