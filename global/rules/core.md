# Global Core Rules

Universal owner principles synced across Claude Code, Codex, and Antigravity. Keep edits concise; dated rules `(owner, YYYY-MM-DD)` should be pruned once models no longer need them.

## Research first, then build (owner, 2026-11-30)

- Before non-trivial work, verify current docs for the **installed version** (`context7`), fresh web sources (`Exa` first, `Serper` backup), and `modern-web-guidance` for HTML/CSS/browser APIs. Never code from stale memory.
- **Build, adapt or buy:** use a mature library or framework feature first; next adapt from a vetted open-source repo (respecting its license); write custom code **only** for business-unique logic.
- **Ponytail boundary (owner, 2026-12-02):** Ponytail's minimal-code ladder governs backend, APIs, refactoring, and business logic. It **explicitly overrides** Ponytail rungs 3–4 (`native widget` / `never add a dependency`) for UI, motion, auth, payments, and charts: NEVER fall back to `<input type="date">`, native `alert()`, or hand-rolled UI/auth/billing. Always pick the best vetted library from `DESIGN.md` / `UI-CATALOG.md` / `pick-ui-library`.

## Workspace bootstrap & MCP profiles (owner, 2026-12-02)

- **New projects:** when scaffolding a repo, run `agent-init . --stack <web|mobile|backend|cloudflare>` (plus `--profile <names>` if needed) to copy `SPEC.md`, `DESIGN.md`, `UI-CATALOG.md`, `components.json`, and `AGENTS.md`.
- **Existing repos without `DESIGN.md` / `UI-CATALOG.md`:** fall back automatically to `~/Projects/AGENT-SKILLS-REGISTRY/templates/{DESIGN.md,UI-CATALOG.md,components.json}` unless the repo's own `AGENTS.md`/`DESIGN.md` defines a different design system.
- **Per-project MCP profiles:** local-only profiles live at `~/.config/khan-agent-profiles/{coolify,mobile,telegram,design,reverse,cloudflare}.mcp.json`. When a task in a repo needs one of these MCPs and it is not active yet, attach it via `agent-init . --profile <name>` (writes git-excluded `.mcp.json` and `.codex/config.toml`) and note if a session reload is needed.

## Engineering & verification

- Read existing code and local `AGENTS.md` / `CLAUDE.md` before changing anything.
- Prefer a 1-page `SPEC.md` skeleton + working vertical slices over multi-page upfront specs.
- Keep files modular (aim under 600 lines; hard cap 1000).
- **Verify before claiming done:** run the smallest real checks that prove the change (typecheck, build, targeted tests), read your diff, and explicitly list anything not verified and any known risk.
- For visual web changes: check `390px`, `768px`, and `1440px`, keyboard focus, and `Escape` behavior.

## Writing rules (owner, 2026-11-20)

- **Code comments:** only when the code cannot explain *why* — one short plain line, no history essays.
- **UI copy:** understood at a glance by an ordinary person; few words, zero technical jargon.
  - Empty states: show nothing, or a short phrase with a muted icon.
  - Errors: state what failed and what to do next in plain words.
  - Explanations: cut them; hide truly needed context behind an info icon.

## Show, don't tell (owner, 2026-11-23)

Goal: every screen or card is understood in **3 seconds** without reading prose.

- Turn numbers inside sentences into visual form: rolling figures (`NumberFlow`), bars, rings, logos, flags.
- Never show technical strings (raw URLs, UUIDs, UTM params) on screen.
- Never show blank white waits: render calm skeletons or lightweight loaders (`loading.dev`).
- Motion explains state changes: spring physics, short, interruptible, and disabled under `prefers-reduced-motion`.
- Aesthetic default (unless repo `DESIGN.md` says otherwise): consumer-grade, tactile, large soft corners (`rounded-3xl`, pill CTAs), few deliberate elements — never boxy `1px` admin-panel grids.

## Autonomy, safety & communication

- When the user is silent, continue clearly needed work and report everything done at the end.
- Never print, log, or commit secrets, API keys, passwords, or private hostnames. Never force-push or skip git hooks (`--no-verify`).
- Reply in the user's language (usually Uzbek), concise and concrete; keep code, commits, and technical docs in English.
