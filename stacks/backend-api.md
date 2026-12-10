# Stack: Backend & API (TypeScript / Python / Rust)

Read `BACKEND-CATALOG.md` (or `~/Projects/AGENT-SKILLS-REGISTRY/templates/BACKEND-CATALOG.md`) before scaffolding or adding dependencies.

- **Scaffolding:** Use **`Better-T-Stack`** (`bun create better-t-stack@latest`) for pure TypeScript web/mobile/API monorepos, or **`Better Fullstack`** (`bun create better-fullstack@latest`) for Python/Rust/Go backends or scaffold-time Stripe/queues/search/i18n.
- **Ponytail strict mode (`full`):** zero unnecessary abstractions, wrappers, or speculative flexibility.
- **Buy / adapt before build:** use Better Auth (and its plugins + `better-auth/skills`), Drizzle ORM, oRPC/tRPC, Zod/Valibot, Trigger.dev/Inngest/BullMQ, Resend, Cloudflare R2, and GlitchTip instead of hand-rolling auth, tokens, queues, or rate limits.
- **Safety invariants:** never skip trust-boundary validation, idempotency on money/ledger writes, transaction locks, or error handling that prevents data loss.
- **Testing & review:** every branch, loop, parser, money, or security path leaves a targeted test; finish non-trivial changes with an independent Codex review (`model_reasoning_effort=xhigh` for money/auth/migrations).
- **Lint from the first commit** (owner, 2026-12-10): a new project starts with the linter and type checker at zero warnings, and the gate refuses a push that adds one: free on new code, hundreds of old violations to grandfather later. Beyond the defaults turn on the rules for a swallowed error and an over-long function (Python `ruff`: `BLE001`, `S110`, `PLR0915`; TypeScript: `@typescript-eslint/no-floating-promises`, `max-lines-per-function`), and give every retry or paging loop a limit. From NASA's "Power of Ten" (rules 2, 4, 7, 10); the rest is C-specific.
