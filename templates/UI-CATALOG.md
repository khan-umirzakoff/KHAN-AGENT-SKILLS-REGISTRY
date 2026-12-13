# UI-CATALOG.md — Our UI libraries, sorted by how sure we are

> **Rule:** never hand-roll UI primitives, toasts, drawers, rolling numbers, icons or micro-interactions. Pick the best fit from here with the `shadcn`, `heroui-react` or `kokonutui` MCP.
> **Order:** 1 Default → 2 Trial → 3 Landing only (restyled to `DESIGN.md`). Never section 4.
> **`Used`** is the number of our projects that have the library installed. `bin/catalog-usage.py --write` fills it: a fact, not taste. The owner moves a library between lists; two or more projects is the usual bar for Default.
> **Pick by meaning, with a picture (trial since 2026-12-06):** the `shadcn-explorer` MCP (`search_components`, then `get_component` with `registry` and `name` as two fields: hit `xevrion:pricing-toggle` is `registry: xevrion`, `name: pricing-toggle`; without it, `curl -sG https://shadcn-explorer.inaridiy.com/api/v1/search --data-urlencode "q=<the need in plain words>" -d registry=<id> -d limit=5`) returns matches with a summary and a real screenshot URL: download it with `curl` and look at it before choosing. Ask one registry from lists 1–3 at a time (`registry=magicui`, no `@`). Not covered yet: `@animate-ui`, `@react-bits`, `@hairline`, `@coss`, `@fancy`; use the `shadcn` search below for those. It is a young one-person service with LLM-written summaries, so a hit is a lead: check the component in its own registry, then show the owner two or three candidates built on one page.
> **Not here?** Search before building: `npx shadcn@latest search @<registry> -q "<need>"` (every registry of the public index works without setup), then `context7`, then the web. Check the licence and the free tier, and restyle to `DESIGN.md`.

## 1. Default — proven in our projects

| Library | Used | Use for | Install / note |
| :--- | ---: | :--- | :--- |
| `@base-ui/react` — **shadcn/ui** on `Base UI`, `Luma` or `Maia` preset | 24 | Foundation (one per repo): Next.js / TanStack Start apps needing full source ownership and soft rounded geometry | `shadcn` MCP / `components.json` |
| `@heroui/react` — **HeroUI v3** | 7 | Foundation (one per repo): consumer apps wanting Tailwind v4 + React Aria + big friendly rounded components out of the box | `@heroui/react-mcp` (`heroui.com`) |
| `@animate-ui` — **Animate UI** | 9 | Drop-in spring physics for existing Base UI / Radix / React Aria primitives | `npx @animate-ui/cli@latest animate all` |
| `motion` | 38 | Standard spring and layout transition engine | `npx motion-ai` MCP/kit |
| `lucide-react` | 55 | Default static icons (shadcn default) | |
| `@phosphor-icons/react` | 12 | Static icons in 6 weights / duotone | |
| `@animateicons/react` (`animateicons.in`) | 2 | **1,500 animated icons** (999 `lu-*` Lucide + 501 `hu-*` Hugeicons): `lu-house`, `lu-landmark`, `lu-handshake`, `lu-hand-coins`, `lu-target`, `lu-piggy-bank`, `hu-bank` | MIT; `bun add @animateicons/react` (includes `useIconHover`) or `npx shadcn add @animateicons/lu-<name>` |
| `sonner` | 29 | Toasts: proper stacking, swipe dismissal and timing | |
| `recharts` | 26 | Charts engine | |
| `@evilcharts` (`evilcharts.com`) | 9 | Animated interactive charts on Recharts / Apache ECharts styled for shadcn | Public source |
| `cmdk` | 19 | Command palette (`Cmd+K`): fast keyboard filtering, accessible combobox | |
| `input-otp` | 11 | OTP / PIN inputs: accessible paste, autofill, keyboard navigation | or `@beui` OTP Input |
| `vaul` | 10 | Drawers and bottom sheets with native-feeling swipe/snap | Prefer `Base UI Drawer` in strict Base UI apps (`vaul` is mature but low-maintenance); also `@beui`; paid alternative if ever needed: `silkhq.com` |
| `@number-flow/react` (`NumberFlow`) | 9 | Animated numbers / balances / prices: exact Cash App/Apple digit spin | Dependency-free, `Intl.NumberFormat` |
| `@paper-design/shaders-react` | 3 | Lightweight GPU backgrounds: canvas `MeshGradient` and `DotOrbit` without Three.js weight | Apache 2.0, zero-dep |
| `@react-bits` (`reactbits.dev`) | 2 | `Glass Surface` (Apple liquid glass), `Animated List`, `Counter`, `Silk` backgrounds | MIT + Commons Clause (free in commercial apps; no reselling as kit) |

## 2. Trial — liked, not yet proven in a project

Favourites by taste (Apple / Cash App / high-craft). Use them when they fit; a library that worked in two projects moves to Default.

### Component registries

| Library | Used | Use for | Licence / note |
| :--- | ---: | :--- | :--- |
| `@skiper-ui` (`skiper-ui.com`) | 1 | High-craft Apple/Family-inspired interactive components and smooth showcases | Free tier requires attribution; Pro removes it |
| `@beui` (`beui.dev`) | 0 | `Dynamic Island`, `Wheel Picker`, `Bloom Menu`, `Card Folder`, `Wave Slider`, `OTP Input`, `QR Code`, `Context Meter`, AI `voice-note` and `voice-orb` (+ 76 matching React Native components) | MIT (free tier) + Pro |
| `@kokonutui` (`kokonutui.com`) | 0 | Fintech and AI components: `Amount Pad`, `Spending Ring`, `Receipt Printer`, `AI Checkout`, `Metric Card`, `ai-tool-approval` press-and-hold, `ai-voice`, `ai-attachment`, `ai-state-loading` | MIT + keyless remote MCP `https://kokonutui.com/mcp` |
| `@hairline` (`hairlineui.com`) | 0 | Tactile fintech and AI chat polish: `spending-ring`, `hold-to-confirm`, `amount-field`, `currency-input`, `action-receipt`, `approval-card`, `morphing-chart`, `voice-bar` | MIT (265+ free components; 13 free blocks + paid Pro) + keyless MCP `https://hairlineui.com/api/mcp` |
| `@beautifului` (`beautifului.dev`) | 0 | Business-owner "Show, don't tell" AI cards: `insight-cards`, `recommendation-card`, `approval-card`, `diff-table`, `filter-table`, `thinking-state` | MIT (skip `SidebarNav`, which needs a paid icon key) |
| `@monstarx` (`monstarx.com/ui`) | 0 | Business AI blocks: `insight-cards` with 7-day bar/sparkline, `recommendation-card`, `approval-card`, `context-cards`, `prompt-bar` | Free registry + keyless MCP `https://monstarx.com/ui/mcp` |
| `@assistant-ui` (`assistant-ui.com`) | 0 | Full chat runtime + 35-component `@assistant-ui/generative-ui` (`Thread`, `promptUser()`, custom SSE adapters; official Base UI `styles/{style}` support) | MIT (13.5k★; hosted Cloud optional) |
| `@interior` (`interior.dev`) | 0 | 63 frame-tuned micro-interactions: `Hold to Confirm`, `Slider Detents`, `Segmented Control`, `Tooltip Group`, `Like Burst`, `CopyButton` | MIT |
| `@rare-ui` (`rareui.com`) | 0 | Apple frosted-glass and spring pieces: `folder-component`, `fluid-orb`, `emoji-reaction`, `notification-bell`, `step-player` | Free for personal and commercial products |
| `@motion-primitives` | 0 | Subdued product micro-interactions: `morphing-dialog`, `morphing-popover`, `floating-toolbar`, `animated-background`, `text-effect` | MIT |
| `@ai-elements` — shadcn/ui AI Elements (`ui.shadcn.com/docs/ai-elements`) | 1 | Official Base UI + Radix AI chat building blocks: `Message Scroller`, `Message`, `Bubble`, `Suggestion`, `Confirmation`, `Questionnaire`, `Plan` | MIT (replaced deprecated `ai-sdk.dev/elements`) |
| `@ui-layouts` (`ui-layouts.com`) | 0 | Curved navbars, animated drawers/tabs, motion numbers, structural landing blocks | MIT |
| `@fancy` (`fancycomponents.dev`) | 0 | Playful physics-based creative micro-interactions | MIT |
| `@coss` — coss ui | 0 | Clean accessible Base UI building blocks (Origin UI successor); can serve as the foundation | `npx shadcn add @coss/...` |

### Icons and animated icons

| Library | Used | Use for | Install / note |
| :--- | ---: | :--- | :--- |
| `@lucide-animated` (`lucide-animated.com`) | 0 | 469 hand-tuned animated Lucide icons (watch alias names: Lucide `House` is `home` here) | MIT; `npx shadcn add @lucide-animated/<name>` |
| `@hugeicons-animated` (`hugeicons-animated.com`) | 0 | 227 animated Hugeicons: soft rounded Apple/Cash App stroke feel | `npx shadcn add @hugeicons-animated/<name>` |
| `@heroicons-animated` (`heroicons-animated.com`) | 0 | 316 animated Heroicons (React + React Native) | MIT; `npx shadcn add @heroicons-animated/<name>` |
| `@itshover` (`itshover.com`) | 0 | 263 animated UI, brand, tech and crypto logos (`github`, `discord`, `bitcoin`) | Apache 2.0; `npx shadcn add @itshover/<name>` |
| `morphicons` (`morphicons.com`) | 0 | Universal spring SVG morph between any two icons (Lucide, Tabler, Heroicons, Phosphor; React and RN, ~7 KB gzip) | MIT; `bun add morphicons` (`<MorphIcon icon={open ? X : Menu} />`) |
| `@hugeicons/react` | 0 | Static rounded consumer icons | |
| `@tabler/icons-react` | 1 | Static icons | |

### Specialist packages

| Library | Used | Use for | Install / note |
| :--- | ---: | :--- | :--- |
| `sileo` | 0 | Physics toasts (Motion physics); alternative to `sonner` | |
| `loading-dev` (`loading.dev`, React 19+) | 0 | 30+ tasteful lightweight loaders (`Arc`, `Morph`, `Orbit`, `Trace`) | |
| `@ui-sdk/core` + `@ui-sdk/react` (`ui-sdk.dev`, beta by `shadcn` / Vercel Labs) | 0 | **Mandatory before hand-rolling complex UI logic** (canvas, timeline, spreadsheet, token input, resizable panes, custom pickers, agent-drivable UI): compose from its 50+ accessible behaviors (`createPopup`, `createSelection`, `createReorder`, `createResize`, `createViewport`, `createVirtualizer`). Not for standard buttons/cards/tabs/drawers where HeroUI/shadcn is already stable | Apache 2.0; skill on demand: `apm install vercel-labs/ui --skill ui-sdk` |
| `@json-render/core` + `@json-render/react` (`json-render.dev`, Vercel Labs) | 0 | Generative UI (LLM JSON/spec → live cards and charts): AI composes KPIs, Recharts, tables and actions strictly from the app's vetted component catalog | Apache 2.0 |
| `@openuidev/react-ui` (`openui.com`, `thesysdev/openui`) | 0 | Generative UI alternative: `OpenUI Lang` saves ~67% tokens vs raw JSON | MIT |
| ElevenLabs UI (`ui.elevenlabs.io`, `elevenlabs/ui`) | 0 | Voice / audio AI primitives: waveform players, agent orbs, push-to-talk recording controls; or `@beui` `voice-note` / `voice-orb` | MIT |
| Mobile (Expo / React Native) | – | `beUI` RN (76 Reanimated components), `HeroUI Native` (`@heroui/native-mcp`), `morphicons/react-native`: matching consumer Apple craft on iOS/Android | |

## 3. Landing only — selective ("bo'ladi")

Only when lists 1–2 do not cover a landing or marketing need. Always adapt surfaces to `DESIGN.md` (`rounded-3xl`, soft depth, zero boxy `1px` borders).

| Library | Used | Use for | Guidance |
| :--- | ---: | :--- | :--- |
| `@magicui` | 11 | Crisp landing accents (`blur-fade`, `marquee`, `bento`) | MIT; max 1–2 accents per landing page |
| `@aceternity` | 0 | Bold hero visuals and spotlights | Free components only; soften corners to match `DESIGN.md` |
| `@cult-ui` | 0 | Selective Apple-style cards and showcases | MIT (`family-drawer` uses `vaul`; prefer Base UI Drawer in strict Base UI apps) |
| `@smoothui` | 0 | Occasional bouncy controls / AI approval blocks | MIT; sparingly, only where lists 1–2 do not fit |
| `@tailark` | 0 | Fast SaaS landing sections (hero, pricing, FAQ) | Free tier; restyle to consumer rounded surfaces per `DESIGN.md` |
| `@shadcnblocks` | 0 | Marketing and page scaffolding blocks (115+ free) | Free blocks only; strip boxy borders to match `DESIGN.md` |

## 4. Never

- `@kibo-ui` — boxy admin-template look
- `@reui` — rigid enterprise grid look
- `@bevel` (`bevel-ui.vercel.app`) — AI-slop skeuomorphic quality
- Default sharp `1px` `shadcn` `New York` / `Nova` boxy admin styling

## 5. Icon rule

Keep one stroke family per app (Lucide OR Hugeicons; never mix stroke styles inside the same nav bar). Animate **navigation, primary buttons and state toggles**; leave passive/decorative list icons static, from the static family matching the active animated set. **Never** hand-draw dozens of custom SVG icon animations; check every icon library above before falling back.

## 6. Design references, visual QA and discovery

- **Brand `DESIGN.md` references (optional inspiration):** `VoltAgent/awesome-design-md` (MIT — Apple, Revolut, Wise, Mercury, Stripe, Airbnb design language specs; never copy boxy enterprise defaults).
- **Visual click-to-fix dev tool:** `benjitaylor/agentation` — click any rendered DOM element in the browser to pass exact component feedback to Claude/Codex.
- **Only when the need appears:** our own shadcn registry (when a component of ours is copied into a second product; measured 2026-12-13: none is shared between CRM, Morefin, YulduzPay and Pixolog).
- **To try on one project first:** `Storybook` 10.3+ with `@storybook/addon-mcp` (official; plugins for Claude Code and Codex). It lets an agent list the project's components and their usage before writing a new one, and run story tests (with `@storybook/addon-vitest`, optionally a11y) on states the running app rarely shows: loading, empty, error. The component-manifest tools are experimental and React only. Read from its source on 2026-12-13, not yet run by us: it moves to Default only if a trial shows agents reuse more or catch state bugs the in-app check misses.
- **Discovery directories (for finding new 0%-slop craft):** `stackskills.dev` (design-engineer skills), `browsable.dev` (324+ searchable shadcn registries with token/ARIA scores), `crafthings.xyz` (shaders/motion/craft tools).
