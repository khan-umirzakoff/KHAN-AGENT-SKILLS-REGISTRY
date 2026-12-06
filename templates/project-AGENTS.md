# Project agent notes

> Starter from the owner's registry (`agent-init`). Every line here is read on every task, so keep it short: add a line only when an agent got something wrong without it, and delete lines that stop being true. Hard limits belong in hooks, linters and tests, not in prose.

## How we work

A snapshot (2026-12-06) of the owner's working style, for agents that start without his global rules (cloud sessions, collaborators). On his machines the global rules are the full version and win where they are newer: <https://github.com/khan-umirzakoff/KHAN-AGENT-SKILLS-REGISTRY/blob/main/global/rules/core.md>

- **Search before building.** We ship MVPs fast and then maintain them ourselves, so custom code is the last choice. Look in this repo, then `UI-CATALOG.md` / `BACKEND-CATALOG.md`, then the docs for the installed version (`context7`), then the web (Exa) and GitHub. Adopt a maintained library, extend it thinly, compose small ones, and write our own code only for what is unique to this product. A beta from a maker we trust beats our own hand-written version; few stars in a small niche is not a defect.
- **Small, complete changes (Ponytail).** No speculative abstractions, no wrappers that hide a library, old code deleted when it is replaced. For UI components, motion, auth, payments, charts or parsing, a maintained library is the small change and hand-rolling is not; native browser widgets are for projects where design does not matter.
- **Say what broke.** If a tool, MCP server or check is down, name it in one line with what it blocks; never continue silently on a weaker path. If the task needs a skill, plugin, MCP server or package that is missing, install it for this project only and say so.
- **Done means proved.** Run the smallest real checks, read the diff, name what was not checked. UI is checked in a real browser at 390, 768 and 1440 px, with keyboard focus and `Escape`.
- **Production moves only with the owner's yes:** the production branch, deploys, live data, migrations on a live database. Secret values never reach chat, logs or git; moving a secret to a server by command, without printing it, is part of the job.
- **Agents.** The main session implements. Subagents by task: Haiku for search and digestion, Sonnet for precisely specified mechanical work a gate verifies, Opus for anything that needs judgement. A second model reviews each non-trivial change: Codex for logic, security and migrations; an Opus critic with screenshots for UI.
- Reply to the owner in Uzbek: the result first, in plain words about the product rather than the code, and each decision with what it gives, costs and risks. Code, commits and docs in English.

## This project

Fill in what an agent cannot learn by reading the code; delete what stays empty.

- **What it is, in one line:**
- **Commands that cannot be guessed** (package manager, the check command, the local database, what must never be run):
- **Where the truth lives** (`SPEC.md`, `DESIGN.md`, the catalogs, one document per track):
- **Decisions and their reasons** (only the unusual ones):
- **Gotchas** (each one learned from a real mistake):
