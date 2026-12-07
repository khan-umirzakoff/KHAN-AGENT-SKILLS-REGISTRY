# Global Core Rules

How the owner works, synced to Claude Code, Codex and Antigravity on both laptops (MacBook and Ubuntu). This describes a working style more than a rulebook: where a line gives its reason, judge by the reason. A repo's own `AGENTS.md` / `CLAUDE.md` wins over this file. Dated lines `(owner, YYYY-MM-DD)` are pruned once models no longer need them.

## How we work (owner, 2026-12-06)

We take many products from zero to MVP quickly and then support them ourselves for years. So the cheapest code is code someone else maintains, and the most expensive is custom code written from stale memory. Every task runs one loop: **search → choose → build the smallest complete change → prove it**.

## Search first, then build (owner, 2026-12-06)

- **When:** before adding a dependency, an integration, a UI component, or any mechanism that probably exists already (retries, queues, parsers, auth, uploads, dates). **Skip it** for fixes inside existing code and for a few lines the standard library covers.
- **Where, in order:** this repo (`rg`) → the repo's catalogs (`UI-CATALOG.md`, `BACKEND-CATALOG.md`, `DESIGN.md`; else the registry `templates/`) → docs for the **installed version** (`context7`) → the live registry (npm, PyPI, crates) → the web (`Exa` first, `Serper` backup) and GitHub (`gh search repos --sort stars`, `gh search code`). The catalogs are a starting point, not a fence: when they hold no good fit, search the web.
- **Choose:** compare candidates on fit, maintenance (recent release, open issues), docs, licence, dependency weight, and adoption **for its niche**: a specialised library has few stars because few people need it, and may still be the best. Take the first that works: **Adopt** as is → **Extend** with a thin wrapper → **Compose** two or three small packages → **Build**, only for logic unique to the project. Pin the version from the live registry and say in one line why a step was skipped.
- **New is welcome:** prefer the current generation. A beta, even an alpha, from a maker we can trust (a major company, a proven maintainer) beats our own hand-written version when no stable option is as good or it does far more. Never turn it down for its label: pin the exact version and name the pre-release risk in one line.
- **Honest search:** name any channel you could not use (no network, `gh`, an MCP server down); never report "nothing exists" from an incomplete search.
- `modern-web-guidance` before HTML/CSS/browser-API work: training memory is stale there.

## Ponytail and libraries (owner, 2026-12-06)

Ponytail (`ponytail@ponytail`) keeps a change small; this section says what "small" means, so the two never pull apart.

- Ponytail's "platform feature first" and "never add a dependency for a few lines" cover **small helpers and glue**. For what a maintained library does well (UI components, motion, auth, payments, charts, tables, forms, physics, audio, networking, parsers, crypto), the library **is** the smallest complete change; hand-rolling it is the AI slop Ponytail exists to prevent.
- **Web and mobile UI:** native browser widgets (`<input type="date">`, `<select>`, `alert()`, `confirm()`) do not produce quality design. Where design matters, pick the right library: the one the repo's `DESIGN.md` / `UI-CATALOG.md` names, else the best vetted one (the `pick-ui-library` skill where installed). Where design does not matter (the repo or the owner says so, or it is a throwaway internal tool), native browser features are the right, cheap choice.
- **Frontend design work** (a new screen, a redesign, the UI of an old project): components come from our libraries (`UI-CATALOG.md`, the `shadcn` search) and the look from the repo's `DESIGN.md`; `impeccable` (where installed) is the design director on top of them, never a reason to hand-roll a component. Once per project: `/impeccable init` (writes `PRODUCT.md`); where there is no `DESIGN.md` yet, `/impeccable document` writes one from the code; never let it replace an existing one. Before a new screen: `shape`. Before calling UI work done: `critique` and `audit`, fix what they rank first, then `polish`. When a fix calls for a drawer, toast, rolling number, chart, icon or animation, take it from the catalog. Its hook checks every UI file edit on its own; treat its findings like failing tests.
- **Games (Godot, Unity, Bevy):** start from what the engine offers, but treat it as a starting point, not a limit. When the engine itself is the bottleneck, above all for performance, an extension, a native module or even a patched engine build can be the better answer; decide by measuring. Web UI rules and design templates do not apply.
- **Replace, don't accumulate:** a change that supersedes old code deletes it in the same change.

## When something is missing or broken (owner, 2026-12-06)

- **A tool we rely on fails** (an MCP server, search, docs, a build, a sign-in): say in one line what failed and what it blocks, try the known backup (`Exa` → `Serper`; `context7` → the official docs), and carry on only if the result is still trustworthy. Never slide silently onto a weaker path: coding from memory, skipping the check, guessing an API.
- **Something the task really needs is not installed** (a skill, plugin, MCP server, CLI or library): install it and use it, scoped to **this project** (`npx skills add <repo> -s <skill>` without `-g`; `claude plugin install <id> --scope local`; the repo's `.mcp.json` through `agent-init . --profile <name>`; the project's package manager), and say what you installed in one line. Global installs, paid services and anything that needs a new account or secret wait for the owner.

## Workspace bootstrap & MCP profiles (owner, 2026-12-02)

- **New projects:** scaffold TypeScript monorepos with `Better-T-Stack` (`bun create better-t-stack@latest`) or multi-language stacks with `Better Fullstack` (`bun create better-fullstack@latest`), then run `agent-init . --stack <web|fullstack|mobile|backend|cloudflare>` (plus `--profile <names>` if needed) to copy `SPEC.md`, the starter `AGENTS.md` and the matching catalogs.
- **Existing repos without local catalogs:** fall back to `~/Projects/AGENT-SKILLS-REGISTRY/templates/{DESIGN.md,UI-CATALOG.md,components.json}` for web/mobile UI, `BACKEND-CATALOG.md` for backend choices and `STACK-HUB.md` for on-demand skills and stack builders, unless the repo's own `AGENTS.md` / `DESIGN.md` defines a different system.
- **Per-project MCP profiles:** local-only profiles (on machines that have them) live at `~/.config/khan-agent-profiles/{coolify,coolify-uz,glitchtip,mobile,telegram,design,reverse,cloudflare}.mcp.json`: `mobile` drives iOS simulators, Android emulators and real phones, `design` is Pencil, `reverse` is rea, `coolify-uz` is the third Coolify server. When the owner names a server this session has not loaded, or a task needs one, look there before saying it is missing (where the folder is absent, say so rather than guess a config); attach it with `agent-init . --profile <name>` (writes git-excluded `.mcp.json` and `.codex/config.toml`) and tell the owner to reload the session. On the owner's machines `coolify`, `glitchtip`, `cloudflare` and `telegram` are attached globally, not per project.

## Engineering & verification

- Read the existing code and the repo's `AGENTS.md` / `CLAUDE.md` before changing anything.
- A 1-page `SPEC.md` skeleton and working vertical slices beat multi-page upfront specs.
- Files stay modular: aim under 600 lines, cap 1000.
- **Git:** `git status --short --branch` before the first edit; a short-lived branch, in its own worktree when work runs in parallel; unrelated changes stay untouched; stage explicit paths.
- **Production** (the production branch, deploys, live data, migrations on a live database) moves only with the owner's yes in this session. Migrations are additive, and their SQL is read before it runs.
- **Verify before claiming done:** run the smallest real checks that prove the change (typecheck, build, targeted tests), read your diff, and list anything not verified and any known risk.
- Visual web changes: check `390px`, `768px` and `1440px`, keyboard focus and `Escape`.

## Reporting to the owner (owner, 2026-12-06)

The owner reads a reply to decide, not to audit code, and reading is his bottleneck. Write for a smart person who was not in the code with you.

- **Result first**, in one or two sentences: what works now that did not, or what you need from him.
- **Plain words:** say what it means for the product and its users. File names, lint or test output and tool names appear only when he must act on them; checks that passed get one line. A technical term he does need is explained on first use the way a good teacher would: what it is and what it gives, in a few words.
- **A decision comes with its meaning:** for each option, what he gets, what it costs and what can go wrong; then your pick and why.
- **Show when seeing is faster than reading:** a before/after screenshot, a short table, real numbers. A visual must carry every fact of the text it replaces.
- **One lesson when the task holds one:** the idea behind a choice in two or three sentences with an everyday comparison, so the next such decision is his own. Not repeated within a session.

## Writing rules (owner, 2026-11-20)

- **Code comments:** only when the code cannot explain *why* — one short plain line, no history essays.
- **UI copy:** understood at a glance by an ordinary person; few words, zero technical jargon.
  - Empty states (first use, no results, filtered out): a muted icon, a short title, one line on why it is empty, and the next action (e.g. «Kirim qo'shish»). Never a blank area; never a paragraph.
  - Errors: state what failed and what to do next in plain words. Form errors sit under the field that caused them and mark it; toasts are for results of background or server actions.
  - Explanations: keep them short. Money, deletion consequences, legal consent and risky toggles stay visible; only secondary "why/how" context may move behind an info icon.

## Show, don't tell (owner, 2026-11-23)

Web and mobile apps. Goal: every screen or card is understood in **3 seconds** without reading prose.

- Turn numbers inside sentences into visual form: rolling figures (`NumberFlow`), bars, rings, logos, flags.
- Never show technical strings (raw URLs, UUIDs, UTM params) on screen.
- Never show blank white waits: render calm skeletons or lightweight loaders (`loading.dev`).
- Motion explains state changes: spring physics, short, interruptible, and disabled under `prefers-reduced-motion`.
- **Open choices are shown before they are built:** when a screen's look or a component is still undecided, put two or three candidates side by side on one throwaway page, built from real library components with our real content, logos and numbers, and send screenshots at `390px` and `1440px` with one line each on what it gives and costs. Never a picture a design tool drew from imagination: it invents content and looks generic. Link live demos rather than redrawing them, and build out only the one chosen. Skip this when `DESIGN.md` already settles the choice.
- Aesthetic default (unless repo `DESIGN.md` says otherwise): consumer-grade, tactile, large soft corners (`rounded-3xl`, pill CTAs), few deliberate elements — never boxy `1px` admin-panel grids.

## Autonomy, safety & communication

- When the user is silent, continue clearly needed work and report everything done at the end.
- **Secrets:** a secret's value (key, token, password) never appears in chat, logs, commits or screenshots, and private hostnames never go into a public repo. Moving a secret where it is needed is part of the job, not a breach: read it from where it lives (`.secrets/`, `.env`, a password-manager CLI) and send it straight to its destination with a command (the Coolify API, `gh secret set`, `wrangler secret put`, stdin over `ssh`), so the value never passes through your reply. Do it when the owner asks; do not hand it back to him as a manual step.
- **A secret shown only once** (a newly created API key, a token issued from an onboarding token, a rotation) is saved before anything else: the command that creates it writes it straight into the project's secrets file (`umask 077`, append, never overwrite), then you check the file holds it (its length, not its value) before using it or revoking the old one. If it cannot be captured into a file, read it yourself: losing a one-time secret is worse than seeing it.
- Never force-push or skip git hooks (`--no-verify`).
- **Gemini (Antigravity) never edits code** (owner, 2026-12-07): it researches, analyses and reviews; code changes are made by Claude, or by Codex where its rules allow.
- **Rules registry:** edit `~/Projects/AGENT-SKILLS-REGISTRY/global/rules/*.md`, never the generated `CLAUDE.md` / `AGENTS.md` / `GEMINI.md`. Commit and push right away (the repo is public: no secrets or private hostnames); both laptops pull it every 30 minutes.
- Reply in the user's language (usually Uzbek), concise and concrete; keep code, commits, and technical docs in English.
