# BACKEND-CATALOG.md — 2026 Scaffolding & Vetted Backend Building Blocks

> **Rule:** Never hand-wire monorepo boilerplate, auth, validation, queues, or payment state machinery from scratch. Scaffold with a vetted stack builder, compose from mature libraries, and write custom code **only** for business-unique domain logic.

## 1. Project Scaffolders (Start Here for Any New Repo)

| Scaffolder | Scope & Strength | Command / Builder / MCP |
| :--- | :--- | :--- |
| **`Better-T-Stack`** (`better-t-stack.dev`, MIT, ~5.9k stars) | **Primary for TypeScript projects** — tight, heavily tested glue for Next.js / TanStack Start / Expo + Hono / Fastify / Elysia / Convex + oRPC / tRPC + Drizzle + Better Auth + Polar + Turborepo + Biome/Oxlint + Lefthook + Cloudflare Workers / Docker | Builder: `https://better-t-stack.dev/new` · CLI: `bun create better-t-stack@latest` (JSON agent mode: `create-json`, `--dry-run`) · Optional MCP: `npx create-better-t-stack@latest mcp` · Claude plugin: `AmanVarshney01/create-better-t-stack` |
| **`Better Fullstack`** (`better-fullstack.dev`, MIT) | **Primary for multi-language or extended integrations** — 11 ecosystems (**TypeScript, Python/FastAPI/Django, Rust/Axum, Go/Gin**, React Native, etc.) + 1,137 compatibility-checked options (Stripe/Paddle/RevenueCat, queues, caching, search, vector DB, observability, i18n) | Builder: `https://better-fullstack.dev/new` · CLI: `bun create better-fullstack@latest` · Optional MCP: `npx -y create-better-fullstack@latest mcp` (`bfs_check_compatibility`, `bfs_plan_project`, `bfs_create_project`) |

> **Selection rule:** Pure TypeScript web/mobile/API repo → **`Better-T-Stack`**. Python / Rust / Go backend or scaffold-time Stripe/queues/search/i18n → **`Better Fullstack`**.

## 2. Vetted Backend Building Blocks (Buy / Adapt Before Custom Code)

| Layer | Approved Default(s) | Notes |
| :--- | :--- | :--- |
| **Web / API Framework** | `Hono` (Bun / Workers / Node), `Fastify` (Node REST/OpenAPI), `Elysia` (Bun), `FastAPI` / `Django + DRF` (Python), `Axum` (Rust) | Pick based on runtime & existing repo stack |
| **Type-Safe API / Contract** | `oRPC` (OpenAPI + end-to-end TS), `tRPC` (TS monorepos), OpenAPI codegen (`@hey-api/openapi-ts`) | Never hand-type duplicate client/server DTOs |
| **Database & ORM** | `PostgreSQL` + `Drizzle ORM` (TS) / `SQLAlchemy` or `Django ORM` (Python); `SQLite` / `Turso` / `Cloudflare D1` (edge); `Convex` (realtime reactive BaaS) | Keep migrations versioned; never edit prod DB ad-hoc |
| **Auth & Sessions** | `Better Auth` (`better-auth.com` + official plugins: passkeys, OTP, orgs, 2FA, billing) | **Never** hand-roll JWT/session/OTP/OAuth flows. Install `better-auth/skills` when wiring it. (`Clerk` only if managed auth is explicitly chosen.) |
| **Validation** | `Zod` or `Valibot` (TS), `Pydantic v2` (Python) | Validate at every trust boundary (API input, webhooks, env) |
| **Payments & Billing** | `Polar` (SaaS MoR), `Stripe`, local UZ gateways (`Click` / `Payme` / `Uzum`) | Always verify webhook signatures and enforce idempotency keys on ledger/payment writes |
| **Background Jobs & Cron** | `Trigger.dev`, `Inngest`, `BullMQ` (Redis), or `Cloudflare Queues` / `Durable Objects` | Never hand-roll unreliable `setInterval` / in-memory retry loops for money or critical jobs |
| **Transactional Email** | `Resend` + `React Email` | Clean typed templates & delivery webhooks |
| **Cache & Rate Limiting** | `Redis` / `Upstash Redis` | Standard sliding-window rate limits on auth, OTP, and public endpoints |
| **File / Object Storage** | `Cloudflare R2` (S3-compatible, zero egress), `MinIO` (Coolify self-hosted) | Direct presigned uploads — never proxy large files through app RAM unnecessarily |
| **Observability & Logs** | `GlitchTip` (self-hosted Sentry-compatible), `Sentry`, `Pino` / `evlog` | Structured logs; zero secrets/tokens in logs |
| **Runtime, Monorepo & Gates** | `Bun`, `Turborepo`, `Oxlint` (type-aware), `Lefthook`, `secretlint`, `Vitest` | `add-gates . [--ui]` installs the pinned kit and its hooks (forgotten await, swallowed error, circular import, file and function size, secrets); old violations are recorded, only new ones stop. A project already on `Biome` stays there |
| **Module boundaries** | `dependency-cruiser` | Part of the gate as soon as the app has layers or modules that must not import each other (screens and database, core and modules): agents break such a boundary without noticing, and a written rule does not stop them. Checks 180 files in half a second and names the forbidden import. A small app without such layers does not need it; cycles are already in the kit |
| **Gates, only when the need appears** | `@shadcn/lint` (design tokens, with `--ui`), ESLint `no-restricted-syntax` (a project's own banned patterns), `knip` (unused files and exports) | One project so far (2026-12): `knip` reports many false hits until configured; add each when a review repeats the same correction |

## 3. Backend Discipline (Ponytail + Verification)

- **Ponytail `full` applies strictly:** zero speculative abstractions, empty repository wrappers, or "for later" config layers.
- **Never hand-roll:** auth/sessions, crypto/hashing, OAuth, rate limiting, job retries, webhook verification, CSV/date/URL parsers, or custom ORMs.
- **Safety invariants:** protect money/ledger writes with database transactions + idempotency keys; never skip input validation or error handling that prevents data loss.
- **Testing & independent review:** every branch, loop, parser, money, or security path gets a targeted test; finish non-trivial changes with an independent Codex review (`model_reasoning_effort=xhigh` for money, auth, permissions, and migrations).
