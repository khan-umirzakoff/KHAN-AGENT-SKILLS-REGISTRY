# UI-CATALOG.md — Approved 0%-Slop Design-Engineer Stack

> **Rule:** Never hand-roll UI primitives, toasts, drawers, rolling numbers, or micro-interactions from scratch. Pick the best fit from this pre-vetted catalog using the `shadcn` MCP, `heroui-react` MCP, or `kokonutui` MCP.

## 1. Foundation (Pick One Core Per Repo)

| Library | Install / MCP | When to use |
| :--- | :--- | :--- |
| **shadcn/ui (`Base UI` + `Luma` or `Maia` preset)** | `shadcn` MCP / `components.json` | Default for Next.js / TanStack Start apps needing full source ownership & soft rounded geometry |
| **HeroUI v3** | `@heroui/react-mcp` (`heroui.com`) | Consumer apps wanting Tailwind v4 + React Aria + big friendly rounded components out of the box |
| **coss ui** (`@coss`) | `npx shadcn add @coss/...` | Clean accessible Base UI building blocks (Origin UI successor) |
| **Animate UI** (`@animate-ui`) | `npx @animate-ui/cli@latest animate all` | Drop-in spring physics for existing Base UI / Radix / React Aria primitives |

## 2. Tactile Apple / Cash App Registries (Shadcn CLI & MCP)

All namespaces below are pre-wired in `templates/components.json`:

| Namespace | Best for | License / Note |
| :--- | :--- | :--- |
| **`@beui`** (`beui.dev`) | `Dynamic Island`, `Wheel Picker`, `Bloom Menu`, `Card Folder`, `Wave Slider`, `OTP Input`, `QR Code`, `Context Meter` (+ 76 matching React Native components!) | MIT (free tier) + Pro |
| **`@kokonutui`** (`kokonutui.com`) | Fintech / consumer components (`Amount Pad`, `Spending Ring`, `Receipt Printer`, `AI Checkout`, `Metric Card`) | MIT + keyless remote MCP `https://kokonutui.com/mcp` |
| **`@skiper-ui`** (`skiper-ui.com`) | High-craft Apple/Family-inspired interactive components & smooth showcases | Free tier requires attribution; Pro removes attribution |
| **`@interior`** (`interior.dev`) | 63 frame-tuned micro-interactions (`Hold to Confirm`, `Slider Detents`, `Segmented Control`, `Tooltip Group`, `Like Burst`, `CopyButton`) | MIT |
| **`@rare-ui`** (`rareui.com`) | Apple frosted-glass & spring pieces (`folder-component`, `fluid-orb`, `emoji-reaction`, `notification-bell`, `step-player`) | Free for personal & commercial products |
| **`@motion-primitives`** | Subdued product micro-interactions (`morphing-dialog`, `morphing-popover`, `floating-toolbar`, `animated-background`, `text-effect`) | MIT |
| **`@lucide-animated`** | 469 smooth Motion-animated Lucide icons | MIT |
| **`@evilcharts`** (`evilcharts.com`) | Animated interactive charts on Recharts / Apache ECharts styled for shadcn | Public source |
| **`@ui-layouts`** (`ui-layouts.com`) | Curved navbars, animated drawers/tabs, motion numbers, structural landing blocks | MIT |
| **`@fancy`** (`fancycomponents.dev`) | Playful physics-based creative micro-interactions | MIT |
| **`@react-bits`** (`reactbits.dev`) | `Glass Surface` (Apple liquid glass), `Animated List`, `Counter`, `Silk` backgrounds | MIT + Commons Clause (free in commercial apps; no reselling as kit) |

### Selective / Accent Only (Use Sparingly — Max 1–2 Hero Moments Per Page)

- **`@magicui`** (MIT) — crisp landing accents (`blur-fade`, `marquee`, `bento`)
- **`@aceternity`** (Free tier only) — bold landing hero visuals
- **`@cult-ui`** (MIT) — selective picks only *(note: `family-drawer` uses `vaul`; prefer Base UI Drawer in strict Base UI apps)*
- **`@smoothui`** — occasional smooth interactive blocks

## 3. Specialist NPM Packages (Never Hand-Roll These!)

| Need | Approved Package | Why |
| :--- | :--- | :--- |
| **Animated numbers / balances / prices** | `@number-flow/react` (`NumberFlow`) | Dependency-free, `Intl.NumberFormat`, exact Cash App/Apple digit spin |
| **Icon-to-icon spring morphing** | `morphicons` | Zero deps (~7 KB gzip), works with Lucide/Tabler/Heroicons on React & React Native |
| **Physics toasts** | `sileo` (Motion physics) or `sonner` | Proper stacking, swipe dismissal, and timing |
| **Refined loading indicators** | `loading-dev` (`loading.dev`, React 19+) | 30+ tasteful lightweight loaders (`Arc`, `Morph`, `Orbit`, `Trace`) |
| **Lightweight GPU backgrounds** | `@paper-design/shaders-react` (Apache 2.0) | Zero-dep canvas `MeshGradient` & `DotOrbit` without Three.js weight |
| **Command palette (`Cmd+K`)** | `cmdk` | Fast keyboard filtering & accessible combobox |
| **Drawers & bottom sheets** | `Base UI Drawer` / `@beui` / `vaul` | Native-feeling swipe/snap sheets *(prefer Base UI Drawer in strict Base UI apps; `vaul` is mature but low-maintenance)* |
| **OTP / PIN inputs** | `input-otp` or `@beui` OTP Input | Accessible paste, autofill, and keyboard navigation |
| **Motion engine** | `motion` (+ `npx motion-ai` MCP/kit) | Standard spring & layout transition engine |
| **Custom complex interactive widgets** *(canvas, timeline, spreadsheet, token input, resizable panes, custom pickers, agent-drivable UI)* | `@ui-sdk/core` + `@ui-sdk/react` (`ui-sdk.dev`, Apache 2.0, beta by `shadcn` / Vercel Labs) | **Mandatory before hand-rolling complex UI logic:** when no ready component above fits, compose from its 50+ accessible behaviors (`createPopup`, `createSelection`, `createReorder`, `createResize`, `createViewport`, `createVirtualizer`) and install its skill on demand (`npx skills add vercel-labs/ui --skill ui-sdk`). Do **not** use for standard buttons/cards/tabs/drawers where HeroUI/shadcn is already stable. |
| **Mobile (Expo / React Native)** | `beUI` RN (76 Reanimated components), `HeroUI Native` (`@heroui/native-mcp`), `morphicons/react-native` | Matching consumer Apple craft on iOS/Android |

## 4. Explicitly Rejected (DO NOT INSTALL)

- `@kibo-ui` — boxy admin-template look
- `@reui` — rigid enterprise grid look
- `@bevel` (`bevel-ui.vercel.app`) — AI-slop skeuomorphic quality
