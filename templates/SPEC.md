# SPEC.md — 1-Page Skeleton

> Keep this under **1 page**. No speculative architectures or 50-page waterfalls — define the real goal, constraints, chosen libraries, and objective verification gate, then ship vertical slices.

## 1. Goal (1–2 sentences)

- What user problem does this solve?
- What does the finished experience look like in 3 seconds?

## 2. Stack & Ready Solutions (Research-First)

- **Core framework:**
- **UI & motion (from `UI-CATALOG.md`):**
- **Auth / DB / Payments / Infra (ready library first):**
- **Business-unique custom logic (the only part we build from scratch):**

## 3. Core Flows (Max 3–5 bullets)

1.
2.
3.

## 4. Non-Negotiable Constraints

- Security / auth / money invariants:
- Out of scope (explicitly NOT building now):

## 5. Verification Gate (Definition of Done)

- [ ] Typecheck & build pass (`bun run check` / `bun run build`)
- [ ] Risky logic (money, auth, parsers, state branches) has targeted tests
- [ ] Visual check at `390px`, `768px`, `1440px` + keyboard focus + `Escape`
- [ ] Independent diff review (Codex for logic/security; Opus + screenshots for UI)
