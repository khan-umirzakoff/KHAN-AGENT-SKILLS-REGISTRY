# STACK-HUB.md — Stack Builders, Design-Brain Skills & Discovery Directory

> Reference hub for picking project stacks, loading specialized design/engineering skills on demand, and discovering fresh 0%-slop craft tools without bloating global context.

## 1. Interactive Project Stack Builders ("Pick Your Stack")

| Site | Purpose | How to use |
| :--- | :--- | :--- |
| **[better-t-stack.dev/new](https://better-t-stack.dev/new)** | Interactive TypeScript full-stack monorepo builder | Pick frontend, backend, ORM, auth, deploy → copy `bun create better-t-stack@latest ...` |
| **[better-fullstack.dev/new](https://better-fullstack.dev/new)** | Interactive 11-language full-stack builder (TS, Python, Rust, Go, RN) | Pick cross-language stack + Stripe/queues/search/i18n → copy `bun create better-fullstack@latest ...` |
| **[ui.shadcn.com/create](https://ui.shadcn.com/create)** | Interactive `shadcn/ui` theme & preset builder | Pick **`Base UI`** + **`Luma`** or **`Maia`** soft-rounded preset (never boxy `New York`/`Nova`) |

## 2. Design-Brain & Agent Skill Hubs

| Site / Repo | Purpose | Status in our setup |
| :--- | :--- | :--- |
| **[stackskills.dev](https://www.stackskills.dev/)** | Curated design-engineer skill stack builder (exports `STACK.md` / `install.sh` / `AGENTS.md`) | Reference hub for building per-project skill stacks |
| **[skills.sh](https://skills.sh/)** (`vercel-labs/skills`) | Official open agent skills directory (`npx skills find` / `check` / `update`) | `find-skills` installed globally |
| **[aiforui.dev/skills](https://aiforui.dev/skills)** (`emilkowalski/skills`) | Emil Kowalski's UI & motion craft skills (Linear/Vercel) | **Global (4):** `apple-design`, `emil-design-eng`, `pick-ui-library`, `animate` · **On-demand:** `animate-expo`, `review-animations`, `remove-animations`, `animation-performance`, `gestures`, `choreograph`, `break-ui`, `ask-sonner` |
| **[jakub.kr/skills](https://jakub.kr/skills)** (`jakubkrehel/skills`) | Jakub Krehel's interface craft & review skills | **Global (3):** `better-ui`, `better-interface`, `interface-review` · **On-demand:** `better-typography`, `better-colors`, `better-layout`, `better-accessibility`, `better-writing`, `explain-interface`, `variant`, `state-machine`, `break`, `upskill` |
| **`pbakaus/impeccable`** | Anti-AI-slop design director: `init`, `shape`, `critique`, `audit`, `polish`, plus a hook that checks every UI file edit | **Global** Claude Code plugin (`impeccable@impeccable`, auto-updating) |
| **`motiondivision/ai-kit`** (`npx motion-ai`) | Official Motion / spring physics skill + MCP | On-demand when tuning complex Motion animations |
| **`jakubkrehel/skills`** → `variant` | Builds several variants of one component in the project and helps pick one | On-demand when a single component is undecided |
| **`affaan-m/ECC`** (`ecc@ecc`) | Large agent harness: 400+ skills, 70+ agents, hook profiles | On-demand per project (`--scope local`, `minimal` profile); never global (~50k always-on tokens). Its search-first workflow is already in the global rules |
| **`VoltAgent/awesome-agent-skills`** | Broad community agent skills index | Discovery only — always scan with `skill-scanner` before installing |

## 3. UI, Icon & Design System Discovery Catalogs

| Site | What it helps you find |
| :--- | :--- |
| **[browsable.dev](https://browsable.dev/?tab=libraries)** | Search 324+ shadcn registries with live Design Token & ARIA scores |
| **[crafthings.xyz](https://crafthings.xyz/)** | Curated craft design, shaders, colors (OKLCH), shadows, and micro-interaction tools |
| **[getdesign.md](https://getdesign.md/)** (`VoltAgent/awesome-design-md`) | Real brand `DESIGN.md` design-language specs (Apple, Revolut, Wise, Mercury, Stripe, Airbnb) |
| **[designeer.org](https://designeer.org/)** | Top design-engineer portfolios and animated React component library comparisons |
| **[ui-sdk.dev](https://ui-sdk.dev/)** (`vercel-labs/ui`) | Headless behavior engine by `shadcn` for complex custom widgets (canvas, timeline, pickers) |

## 4. On-Demand Per-Project Skill Recipes (Never Bloat Global!)

Run inside a specific repository only when that task/stack needs it (`apm` commits them; see `global/rules/guides/setup.md`):

```bash
# Deep UI / typography / color / motion audit pass
apm install emilkowalski/skills --skill review-animations --skill remove-animations --skill gestures
apm install jakubkrehel/skills --skill better-typography --skill better-colors --skill explain-interface

# Rich motion with the Motion library (drag, scroll scenes, gestures, reorder): Motion's own free docs and example search.
# Not for a plain window or list: there it changed nothing (2026-12-23, one run each, same cost, twice the time).
# Its paid half (Motion+, $399 once: source of 580+ examples, performance audit) waits for the owner.
apm install --mcp motion --url https://mcp.motion.dev
apm install motiondivision/ai-kit --skill animate --skill docs

# Next.js / React performance, UX & Lighthouse CWV audit
apm install vercel-labs/agent-skills --skill vercel-react-best-practices --skill web-design-guidelines
apm install addyosmani/web-quality-skills --skill web-quality-audit

# Custom complex interactive widgets (canvas, timeline, spreadsheet, custom pickers)
apm install vercel-labs/ui --skill ui-sdk

# Backend / Auth / DB
apm install better-auth/skills

# Mobile (Expo / React Native)
apm install emilkowalski/skills --skill animate-expo
apm install expo/skills

# Security & untrusted-skill auditing
apm install getsentry/skills --skill skill-scanner
apm install trailofbits/skills

# Clarification & root-cause debugging (official repos only!)
apm install mattpocock/skills --skill grill-me
```
