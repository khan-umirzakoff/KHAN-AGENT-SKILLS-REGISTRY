# Stack: Backend & API (Fastify / Drizzle / BetterAuth / Django)

- **Ponytail strict mode (`full`):** zero unnecessary abstractions, wrappers, or speculative flexibility.
- **Buy / adapt before build:** use Better Auth (and its plugins), Drizzle ORM, Zod/Valibot, native framework routing/validation, and mature queue/cache adapters instead of custom auth, token, or rate-limit implementations.
- **Safety invariants:** never skip trust-boundary validation, idempotency on money/ledger writes, transaction locks, or error handling that prevents data loss.
- **Testing & review:** every branch, loop, parser, money, or security path leaves a targeted test; finish non-trivial changes with an independent Codex review (`model_reasoning_effort=xhigh` for money/auth/migrations).
