# Global Core Rules

Universal owner principles synced across Claude Code, Codex, and Antigravity on both laptops (MacBook and Ubuntu). A repo's own `AGENTS.md` / `CLAUDE.md` wins over these global rules. Keep edits concise; dated rules `(owner, YYYY-MM-DD)` should be pruned once models no longer need them.

## Research first, then build (owner, 2026-11-30)

- Before non-trivial work, verify current docs for the **installed version** (`context7`), fresh web sources (`Exa` first, `Serper` backup), and `modern-web-guidance` for HTML/CSS/browser APIs. Never code from stale memory.

## Libraries before custom code (owner, 2026-12-04)

- **Order:** the platform's, framework's or engine's own feature → a mature, maintained library → adapt a vetted open-source repo (license respected) → our own code, only for logic unique to the project. Search before choosing (docs for the installed version, then the web), check the version against the live registry, pin it, and record why when you skip a step.
- **Ponytail boundary:** Ponytail's "never add a dependency for a few lines" covers small helpers. It never justifies hand-rolling what a maintained library does well: UI components, motion, auth, payments, charts, physics, audio, networking, parsers, crypto.
- **Web and mobile UI:** native browser widgets (`<input type="date">`, `alert()`) are not finished UI. Use the library the repo's `DESIGN.md` / `UI-CATALOG.md` names, else the best vetted one (the `pick-ui-library` skill where installed).
- **Games (Godot, Unity, Bevy):** the engine's own node or setting is the first step. Web UI rules and design templates do not apply.
- The repo's own `AGENTS.md` / `DESIGN.md` wins over this section.

## Workspace bootstrap & MCP profiles (owner, 2026-12-02)

- **New projects:** scaffold TypeScript monorepos with `Better-T-Stack` (`bun create better-t-stack@latest`) or multi-language/extended stacks with `Better Fullstack` (`bun create better-fullstack@latest`), then run `agent-init . --stack <web|fullstack|mobile|backend|cloudflare>` (plus `--profile <names>` if needed) to copy `SPEC.md`, `AGENTS.md`, and the matching catalogs.
- **Existing repos without local catalogs:** fall back automatically to `~/Projects/AGENT-SKILLS-REGISTRY/templates/{DESIGN.md,UI-CATALOG.md,components.json}` for web/mobile UI, `BACKEND-CATALOG.md` for backend/API choices, and `STACK-HUB.md` for on-demand skills & stack builders — unless the repo's own `AGENTS.md`/`DESIGN.md` defines a different system.
- **Per-project MCP profiles:** local-only profiles (on machines that have them) live at `~/.config/khan-agent-profiles/{coolify,mobile,telegram,design,reverse,cloudflare}.mcp.json`. When a task in a repo needs one of these MCPs and it is not active yet, attach it via `agent-init . --profile <name>` (writes git-excluded `.mcp.json` and `.codex/config.toml`) and note if a session reload is needed.

## Engineering & verification

- Read existing code and local `AGENTS.md` / `CLAUDE.md` before changing anything.
- Prefer a 1-page `SPEC.md` skeleton + working vertical slices over multi-page upfront specs.
- Keep files modular (aim under 600 lines; hard cap 1000).
- **Verify before claiming done:** run the smallest real checks that prove the change (typecheck, build, targeted tests), read your diff, and explicitly list anything not verified and any known risk.
- For visual web changes: check `390px`, `768px`, and `1440px`, keyboard focus, and `Escape` behavior.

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
- Aesthetic default (unless repo `DESIGN.md` says otherwise): consumer-grade, tactile, large soft corners (`rounded-3xl`, pill CTAs), few deliberate elements — never boxy `1px` admin-panel grids.

## Autonomy, safety & communication

- When the user is silent, continue clearly needed work and report everything done at the end.
- Never print, log, or commit secrets, API keys, passwords, or private hostnames. Never force-push or skip git hooks (`--no-verify`).
- **Rules registry:** edit `~/Projects/AGENT-SKILLS-REGISTRY/global/rules/*.md`, never the generated `CLAUDE.md` / `AGENTS.md` / `GEMINI.md`. Commit and push right away (the repo is public: no secrets or private hostnames); both laptops pull it every 30 minutes.
- Reply in the user's language (usually Uzbek), concise and concrete; keep code, commits, and technical docs in English.
