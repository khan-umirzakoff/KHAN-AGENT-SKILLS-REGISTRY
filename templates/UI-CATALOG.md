# UI-CATALOG.md — Approved 0%-Slop Design-Engineer Stack

> **Rule:** Never hand-roll UI primitives, toasts, drawers, rolling numbers, icons, or micro-interactions from scratch. Pick the best fit from this tiered catalog using the `shadcn`, `heroui-react`, or `kokonutui` MCP.
> **Priority order:** Section 1 (Core) → Section 2 (Tier 1 Favorites) → Section 4–5 (Icons & Specialists) → Section 3 (Tier 2 Selective, restyled to `DESIGN.md`). Never touch Section 7 (Rejected).

## 1. Foundation (Pick One Core Per Repo)

| Library | Install / MCP | When to use |
| :--- | :--- | :--- |
| **shadcn/ui (`Base UI` + `Luma` or `Maia` preset)** | `shadcn` MCP / `components.json` | Default for Next.js / TanStack Start apps needing full source ownership & soft rounded geometry |
| **HeroUI v3** | `@heroui/react-mcp` (`heroui.com`) | Consumer apps wanting Tailwind v4 + React Aria + big friendly rounded components out of the box |
| **coss ui** (`@coss`) | `npx shadcn add @coss/...` | Clean accessible Base UI building blocks (Origin UI successor) |
| **Animate UI** (`@animate-ui`) | `npx @animate-ui/cli@latest animate all` | Drop-in spring physics for existing Base UI / Radix / React Aria primitives |

## 2. Tier 1 — Primary Favorites (Apple / Cash App / High-Craft)

Always check these registries **first** (all pre-wired in `templates/components.json`):

| Namespace | Best for | License / Note |
| :--- | :--- | :--- |
| **`@skiper-ui`** (`skiper-ui.com`) | High-craft Apple/Family-inspired interactive components & smooth showcases | Free tier requires attribution; Pro removes attribution |
| **`@beui`** (`beui.dev`) | `Dynamic Island`, `Wheel Picker`, `Bloom Menu`, `Card Folder`, `Wave Slider`, `OTP Input`, `QR Code`, `Context Meter`, AI `voice-note` & `voice-orb` (+ 76 matching React Native components!) | MIT (free tier) + Pro |
| **`@kokonutui`** (`kokonutui.com`) | Fintech & AI components (`Amount Pad`, `Spending Ring`, `Receipt Printer`, `AI Checkout`, `Metric Card`, `ai-tool-approval` press-and-hold, `ai-voice`, `ai-attachment`, `ai-state-loading`) | MIT + keyless remote MCP `https://kokonutui.com/mcp` |
| **`@hairline`** (`hairlineui.com`) | Tactile fintech & AI chat polish (`spending-ring`, `hold-to-confirm`, `amount-field`, `currency-input`, `action-receipt`, `approval-card`, `morphing-chart`, `voice-bar`) | MIT (265+ free components; 13 free blocks + paid Pro) + keyless MCP `https://hairlineui.com/api/mcp` |
| **`@beautifului`** (`beautifului.dev`) | Business-owner "Show, don't tell" AI cards (`insight-cards`, `recommendation-card`, `approval-card`, `diff-table`, `filter-table`, `thinking-state`) | MIT *(skip `SidebarNav` which needs paid icon key)* |
| **`@monstarx`** (`monstarx.com/ui`) | Business AI blocks (`insight-cards` w/ 7-day bar/sparkline, `recommendation-card`, `approval-card`, `context-cards`, `prompt-bar`) | Free registry + keyless MCP `https://monstarx.com/ui/mcp` |
| **`@assistant-ui`** (`assistant-ui.com`) | Full chat runtime + **35-component `@assistant-ui/generative-ui`** (`Thread`, `promptUser()`, custom SSE adapters; official Base UI `styles/{style}` support) | MIT (13.5k★; hosted Cloud optional) |
| **`@interior`** (`interior.dev`) | 63 frame-tuned micro-interactions (`Hold to Confirm`, `Slider Detents`, `Segmented Control`, `Tooltip Group`, `Like Burst`, `CopyButton`) | MIT |
| **`@rare-ui`** (`rareui.com`) | Apple frosted-glass & spring pieces (`folder-component`, `fluid-orb`, `emoji-reaction`, `notification-bell`, `step-player`) | Free for personal & commercial products |
| **`@motion-primitives`** | Subdued product micro-interactions (`morphing-dialog`, `morphing-popover`, `floating-toolbar`, `animated-background`, `text-effect`) | MIT |
| **shadcn/ui AI Elements** (`ui.shadcn.com/docs/ai-elements`) | Official Base UI + Radix AI chat building blocks (`Message Scroller`, `Message`, `Bubble`, `Suggestion`, `Confirmation`, `Questionnaire`, `Plan`) | MIT *(replaced deprecated `ai-sdk.dev/elements`)* |
| **`@evilcharts`** (`evilcharts.com`) | Animated interactive charts on Recharts / Apache ECharts styled for shadcn | Public source |
| **`@ui-layouts`** (`ui-layouts.com`) | Curved navbars, animated drawers/tabs, motion numbers, structural landing blocks | MIT |
| **`@fancy`** (`fancycomponents.dev`) | Playful physics-based creative micro-interactions | MIT |
| **`@react-bits`** (`reactbits.dev`) | `Glass Surface` (Apple liquid glass), `Animated List`, `Counter`, `Silk` backgrounds | MIT + Commons Clause (free in commercial apps; no reselling as kit) |

## 3. Tier 2 — Selective / "Bo'ladi" / Landing Blocks

Use **selectively** when Tier 1 doesn't cover a landing/marketing need — always adapt surfaces to `DESIGN.md` (`rounded-3xl`, soft depth, zero boxy `1px` borders):

| Namespace | Best for | Guidance |
| :--- | :--- | :--- |
| **`@magicui`** (MIT) | Crisp landing accents (`blur-fade`, `marquee`, `bento`) | Max 1–2 accents per landing page |
| **`@aceternity`** (Free tier only) | Bold hero visuals & spotlights | Free components only; soften corners to match `DESIGN.md` |
| **`@cult-ui`** (MIT) | Selective Apple-style cards & showcases | Use selectively *(note: `family-drawer` uses `vaul`; prefer Base UI Drawer in strict Base UI apps)* |
| **`@smoothui`** (MIT) | Occasional bouncy controls / AI approval blocks | Use sparingly — only where Tier 1 doesn't fit |
| **`@tailark`** (Free tier) | Fast SaaS landing sections (hero, pricing, FAQ) | Restyle to consumer rounded surfaces per `DESIGN.md` |
| **`@shadcnblocks`** (115+ free blocks) | Marketing & page scaffolding blocks | Free blocks only; strip boxy borders to match `DESIGN.md` |

## 4. Icons & Animated Icons (Check ALL Before Falling Back!)

> **Rule:** Keep one stroke family per app (e.g., Lucide OR Hugeicons — never mix stroke styles inside the same nav bar). Animate **navigation, primary buttons, and state toggles**; leave passive/decorative list icons static. **Never** hand-draw dozens of custom SVG icon animations.

| Library | Coverage / Style | Install / Note |
| :--- | :--- | :--- |
| **`@animateicons`** (`animateicons.in`, MIT) | **1,500 animated icons** (**999 `lu-*` Lucide** + **501 `hu-*` Hugeicons**) — covers `lu-house`, `lu-landmark`, `lu-handshake`, `lu-hand-coins`, `lu-target`, `lu-piggy-bank`, `hu-bank`, etc. | `bun add @animateicons/react` (includes `useIconHover`) or `npx shadcn add @animateicons/lu-<name>` |
| **`@lucide-animated`** (`lucide-animated.com`, MIT) | **469 hand-tuned animated Lucide icons** *(watch alias names: Lucide `House` is `home` here!)* | `npx shadcn add @lucide-animated/<name>` |
| **`@hugeicons-animated`** (`hugeicons-animated.com`) | **227 animated Hugeicons** — soft rounded Apple/Cash App stroke feel | `npx shadcn add @hugeicons-animated/<name>` |
| **`@heroicons-animated`** (`heroicons-animated.com`, MIT) | **316 animated Heroicons** (React + React Native) | `npx shadcn add @heroicons-animated/<name>` |
| **`@itshover`** (`itshover.com`, Apache 2.0) | **263 animated UI, brand, tech & crypto logos** (`github`, `discord`, `bitcoin`, etc.) | `npx shadcn add @itshover/<name>` |
| **`morphicons`** (`morphicons.com`, MIT) | **Universal spring SVG morph** between *any* two icons (Lucide, Tabler, Heroicons, Phosphor — React & RN, ~7 KB gzip) | `bun add morphicons` (`<MorphIcon icon={open ? X : Menu} />`) |
| **Static base icon families** | `lucide-react` (default shadcn), `@hugeicons/react` (rounded consumer), `@phosphor-icons/react` (6 weights/duotone), `@tabler/icons-react` | Use for passive/decorative icons matching the active animated set |

## 5. Specialist NPM Packages & Complex Widgets (Never Hand-Roll!)

| Need | Approved Package | Why |
| :--- | :--- | :--- |
| **Animated numbers / balances / prices** | `@number-flow/react` (`NumberFlow`) | Dependency-free, `Intl.NumberFormat`, exact Cash App/Apple digit spin |
| **Physics toasts** | `sileo` (Motion physics) or `sonner` | Proper stacking, swipe dismissal, and timing |
| **Refined loading indicators** | `loading-dev` (`loading.dev`, React 19+) | 30+ tasteful lightweight loaders (`Arc`, `Morph`, `Orbit`, `Trace`) |
| **Lightweight GPU backgrounds** | `@paper-design/shaders-react` (Apache 2.0) | Zero-dep canvas `MeshGradient` & `DotOrbit` without Three.js weight |
| **Command palette (`Cmd+K`)** | `cmdk` | Fast keyboard filtering & accessible combobox |
| **Drawers & bottom sheets** | `Base UI Drawer` / `@beui` / `vaul` | Native-feeling swipe/snap sheets *(prefer Base UI Drawer in strict Base UI apps; `vaul` is mature but low-maintenance; paid commercial alternative if ever needed: `silkhq.com`)* |
| **OTP / PIN inputs** | `input-otp` or `@beui` OTP Input | Accessible paste, autofill, and keyboard navigation |
| **Motion engine** | `motion` (+ `npx motion-ai` MCP/kit) | Standard spring & layout transition engine |
| **Custom complex interactive widgets** *(canvas, timeline, spreadsheet, token input, resizable panes, custom pickers, agent-drivable UI)* | `@ui-sdk/core` + `@ui-sdk/react` (`ui-sdk.dev`, Apache 2.0, beta by `shadcn` / Vercel Labs) | **Mandatory before hand-rolling complex UI logic:** when no ready component above fits, compose from its 50+ accessible behaviors (`createPopup`, `createSelection`, `createReorder`, `createResize`, `createViewport`, `createVirtualizer`) and install its skill on demand (`npx skills add vercel-labs/ui --skill ui-sdk`). Do **not** use for standard buttons/cards/tabs/drawers where HeroUI/shadcn is already stable. |
| **Generative UI (LLM JSON/Spec → Live Cards & Charts)** | `@json-render/core` + `@json-render/react` (`json-render.dev`, Apache 2.0, Vercel Labs) or `@openuidev/react-ui` (`openui.com`, MIT, `thesysdev/openui`) | Let AI compose live KPIs, Recharts, tables, and actions strictly from your app's vetted component catalog (`OpenUI Lang` saves ~67% tokens vs raw JSON) |
| **Voice / Audio AI primitives (specialized)** | `ui.elevenlabs.io` (`elevenlabs/ui`, MIT) or `@beui` (`voice-note` / `voice-orb`) | Waveform players, agent orbs, and push-to-talk recording controls |
| **Mobile (Expo / React Native)** | `beUI` RN (76 Reanimated components), `HeroUI Native` (`@heroui/native-mcp`), `morphicons/react-native` | Matching consumer Apple craft on iOS/Android |

## 6. Design References, Visual QA & Discovery

- **Brand `DESIGN.md` references (optional inspiration):** `VoltAgent/awesome-design-md` (MIT — Apple, Revolut, Wise, Mercury, Stripe, Airbnb design language specs; never copy boxy enterprise defaults).
- **Visual click-to-fix dev tool:** `benjitaylor/agentation` — click any rendered DOM element in the browser to pass exact component feedback to Claude/Codex.
- **Discovery directories (for finding new 0%-slop craft):** `stackskills.dev` (design-engineer skills), `browsable.dev` (324+ searchable shadcn registries with token/ARIA scores), `crafthings.xyz` (shaders/motion/craft tools).

## 7. Explicitly Rejected (NEVER INSTALL)

- `@kibo-ui` — boxy admin-template look
- `@reui` — rigid enterprise grid look
- `@bevel` (`bevel-ui.vercel.app`) — AI-slop skeuomorphic quality
- Default sharp `1px` `shadcn` `New York` / `Nova` boxy admin styling
