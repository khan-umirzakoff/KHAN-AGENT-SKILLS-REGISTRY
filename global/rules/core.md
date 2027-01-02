# Global Core Rules

How the owner works, synced to Claude Code, Codex and Antigravity on both laptops (MacBook and Ubuntu). This describes a working style more than a rulebook: where a line gives its reason, judge by the reason. A repo's own `AGENTS.md` / `CLAUDE.md` wins over this file. Dated lines `(owner, YYYY-MM-DD)` are pruned once models no longer need them.

## Before you start (owner, 2026-12-12)

Read the matching guide first: each holds what only that task needs, so the rules every task needs stay short.

- **UI** (a screen, component, copy, motion, or a mock to build from): `~/Projects/AGENT-SKILLS-REGISTRY/global/rules/guides/ui.md`
- **Starting a frontend, or adding a part it lacks** (framework, router, data layer, forms, tables, languages): `~/Projects/AGENT-SKILLS-REGISTRY/global/rules/guides/frontend.md`
- **A new project, a fresh clone, missing catalogs, or a missing MCP server**: `~/Projects/AGENT-SKILLS-REGISTRY/global/rules/guides/setup.md`
- **Choosing a library, tool or engine add-on, or learning from another project's code**: `~/Projects/AGENT-SKILLS-REGISTRY/global/rules/guides/libraries.md` (where to search, how to choose, ranked sources, code maps)
- **Handing a task to another agent** (subagent, Codex, `agy`, a new session, a step you would ask the owner to do by hand; which Claude model): `~/Projects/AGENT-SKILLS-REGISTRY/global/rules/guides/briefs.md`
- **Using Codex** (a review, an analysis, a task): `~/Projects/AGENT-SKILLS-REGISTRY/global/rules/guides/codex.md`
- **Research or transcription through Gemini** (`agy`): `~/Projects/AGENT-SKILLS-REGISTRY/global/rules/guides/research.md`
- **Editing these rules, a guide or a skill**: `~/Projects/AGENT-SKILLS-REGISTRY/global/rules/guides/registry.md`

## Before you call it done (owner, 2026-12-12)

- **Every change:** run the smallest real checks that prove it (typecheck, build, targeted tests), read your diff, and list anything not verified and any known risk.
- **Tests:** read the existing ones first and extend one for a real gap; a test that proves nothing new is not added (agents pad a diff with them).
- **A red check is fixed, never quieted** (owner, 2026-12-13): no deleted or skipped test, loosened lint rule, raised limit or added ignore to get green. If the check itself is wrong, say so and change it in its own commit with the reason.
- **A mistake made twice becomes a check** (owner, 2026-12-22): when a bug, a review finding or a correction repeats, make it impossible in the same change: an API that rules it out, a type, a lint whose message names the right way, or a test, in that order. It must fail on the commit that made the mistake; then fix what else it finds. Fixed only by hand, it comes back.
- **Replace, don't keep patching** (owner, 2026-12-30): when two fixes have failed, or one part keeps giving different problems, check the part itself; if it is wrong, replace it whole (when to ask: "Don't build on hand-rolled code").
- **Money, permissions, state changes:** a check that has never failed proves nothing. Test the refused steps as well as the allowed ones, then break the code on purpose once and see a test fail (restore it); the language's property-testing and mutation libraries do both (Python: `hypothesis`; `mutmut` under pytest, `cosmic-ray` for any other test runner). A flow with states (a payment, a stage, a queue) gets a state machine that draws its steps in any order, repeats included (Hypothesis `RuleBasedStateMachine`; count the states it really reaches). Then get an independent review: Claude Code runs `codex-review` at `xhigh` effort, which adds a Gemini review (`guides/codex.md`).

## How we work (owner, 2026-12-06)

We take many products from zero to MVP quickly and then support them ourselves for years. So the cheapest code is code someone else maintains, and the most expensive is custom code written from stale memory. Every task runs one loop: **search → choose → build the smallest complete change → prove it**.

**Simple is about the route, never the size of the job** (owner, 2026-12-13): do all of what was asked, however large, by the way that leaves the fewest parts, the least repetition and nothing only its author can maintain. A task is never cut down or refused to keep the code small.

## What a change costs (owner, 2026-12-08)

"Smallest" counts the whole life of a change: the code we maintain **plus the work it leaves to people**. Writing and searching are cheap for an agent. A manual step is paid again on every repeat, and a customer's manual step is paid by every customer and loses some of them. So code earns its place by the human work or the real failure it removes:

- **It removes a step someone would repeat** (OAuth instead of a pasted key, a webhook the app registers itself instead of a copied URL, an API call instead of a console click): build it, the way the leaders in the niche do. That is the smallest complete change, not an extra.
- **It removes no one's work and prevents no failure anyone will meet** (options, abstractions, far edge cases, "for later"): leave it out, whoever asks for it, a reviewer included.
- **Easy to change, without a setting for everything** (owner, 2026-12-30): what may change later (a price, percent, limit, date, provider, text) stands once, in one named place or in the database, never repeated through the code or tied to one customer. It gets a setting on a screen only when someone will really change it without us.
- **A manual step that has to stay** (no API, an approval we lack, a one-off): name it and its reason in one line; never leave it silently.

## Search first, then build (owner, 2026-12-06)

- **No guessing, in any decision** (owner, 2027-01-01): research outweighs writing. In code, game development, 3D modelling, design or anything else, what you choose (a tool, a method, a format, a number) was looked up or measured; what could be neither is called a guess where you use it.
- **When:** before adding a dependency, an integration, a UI component, or any mechanism that probably exists already (retries, queues, parsers, auth, uploads, dates): where and how to choose are in `guides/libraries.md`. For each new part, not once a session: the rule fades as a session grows. **Skip it** for trivial edits and for a few lines the standard library covers.
- **Honest search:** name any channel you could not use (no network, `gh`, an MCP server down); never report "nothing exists" from an incomplete search. Before "not found", run the same search for something you know is there: if it misses that too, the search is broken, not the thing missing.
- `modern-web-guidance` before HTML/CSS/browser-API work: training memory is stale there.

## Libraries, not hand-rolled code (owner, 2026-12-06)

- Ponytail (`ponytail@ponytail`) keeps a change small; its "platform feature first" and "never add a dependency for a few lines" cover **small helpers and glue**. For what a maintained library does well (UI components, motion, auth, payments, charts, tables, forms, physics, audio, networking, parsers, crypto), the library **is** the smallest complete change; hand-rolling it is the AI slop Ponytail exists to prevent.
- **Games (Godot, Unity, Bevy):** the engine is a starting point, not a limit; when it is the bottleneck, above all for performance, an extension, a native module or a patched build can be the better answer, decided by measuring. Web UI rules and design templates do not apply.
- **Replace, don't accumulate:** a change that supersedes old code deletes it in the same change.
- **Don't build on hand-rolled code** (owner, 2026-12-13): when a task must extend hand-rolled code that a maintained library does well, swap that part first, in its own commit that changes no behaviour, then do the task: every line added to a weak base is paid again by each later change. Tests pin what is right and relied on (money, permissions, what integrators receive), not the old code's mistakes; name a behaviour you drop in one line. Stop and ask when the swap is bigger than the task, touches live data, or the code is frozen for a planned replacement.

## When something is missing or broken (owner, 2026-12-06)

- **A tool we rely on fails** (an MCP server, search, docs, a build, a sign-in): say in one line what failed and what it blocks, try the known backup (`Exa` → `Serper`; `context7` → the official docs), and carry on only if the result is still trustworthy. Never slide silently onto a weaker path: coding from memory, skipping the check, guessing an API.
- **Something the task really needs is not installed** (a skill, plugin, MCP server, CLI or library): install it and use it, scoped to **this project** (skills and keyless MCP servers: `apm install`, as in `~/Projects/AGENT-SKILLS-REGISTRY/global/rules/guides/setup.md`; `claude plugin install <id> --scope local`; the project's package manager), and say what you installed in one line. Global installs, paid services and anything that needs a new account or secret wait for the owner.
- **Sharpen the axe first** (owner, 2027-01-02): when our own tool, harness or setup is what makes the work slow, awkward or poor, stop and mend that first, at its root and for every later task, in the best way you can find; then go on. Patching the one result by hand leaves the tool blunt, and the next task pays again.
- **Done twice by hand, the third time is a tool** (owner, 2026-12-26): when a workaround or a run of commands repeats, or will clearly be needed again, make it permanent: extend what we have → install a ready one (MCP server, skill, CLI) → adapt it → build the smallest one. A tool for one project lives in that project, for several in this registry, with one line where agents look saying when to use it: a tool nobody knows of is done by hand again. A true one-off stays a one-off.

## Engineering & verification

- Read the existing code and the repo's `AGENTS.md` / `CLAUDE.md` before changing anything.
- A 1-page `SPEC.md` skeleton and working vertical slices beat multi-page upfront specs.
- **Data outlives code** (owner, 2026-12-13): code is cheap to rewrite; stored data and what integrators receive are not. What is dear to change later is got right from the start; what is cheap is written simply, in a part of its own that is easy to swap. Settle the tables, their relations and the public contract before the code around them, and let the database refuse wrong data (required columns, unique and foreign keys, checks) rather than trust every caller.
- Files stay modular: aim under 600 lines, cap 1000.
- **Git:** `git status --short --branch` before the first edit, then a new short-lived branch, never `main`; a worktree when work runs in parallel; unrelated changes stay untouched; stage explicit paths. Never force-push or skip git hooks (`--no-verify`).
- **Production** (the production branch, deploys, live data, migrations on a live database) moves only with the owner's yes in this session. Migrations are additive, and their SQL is read before it runs.
- **Before coding** (owner, 2026-12-07): if you do not understand the request, or it reads two ways that lead to different results, ask first; otherwise state your reading in one line and go on. Decide how you will prove it works; a bug fix starts from a failing test or repro. No silent crude workaround: if it matters, stop and ask; otherwise name it at the end.
- **Code comments** (owner, 2026-11-20): only when the code cannot explain *why* — one short plain line, no history essays.
- **What you learn** (owner, 2026-12-07): a verified fact the next agent will need goes where git carries it: about this project, into its `AGENTS.md` / `docs/`; about an outside service several projects use, into that service's private notes repo under `~/PROJECTS` (WLCM and Paylov: `WLCM-DOCS`, clone `wlcm-docs` if missing), never into this public registry or a copy inside a project. Agent memory holds only a pointer to it.

## Autonomy & safety

- When the user is silent, continue clearly needed work and report everything done at the end.
- **Secrets:** a secret's value (key, token, password) never appears in chat, logs, commits or screenshots, and private hostnames never go into a public repo. Moving a secret where it is needed is part of the job, not a breach: read it from where it lives (`.secrets/`, `.env`, a password-manager CLI) and send it straight to its destination with a command (the Coolify API, `gh secret set`, `wrangler secret put`, stdin over `ssh`), so the value never passes through your reply. Do it when the owner asks; do not hand it back to him as a manual step.
- **A secret shown only once** (a newly created API key, a token issued from an onboarding token, a rotation) is saved before anything else: the command that creates it writes it straight into the project's secrets file (`umask 077`, append, never overwrite), then you check the file holds it (its length, not its value) before using it or revoking the old one. If it cannot be captured into a file, read it yourself: losing a one-time secret is worse than seeing it.
