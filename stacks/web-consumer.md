# Stack: Consumer Web App (Next.js / TanStack Start)

- **Foundation:** `shadcn/ui` on Base UI (`Luma` or `Maia` soft-rounded preset) **or** `HeroUI v3` (Tailwind v4 + React Aria). Add `@animate-ui` for drop-in spring primitives.
- **Component discovery:** Read `DESIGN.md` and `UI-CATALOG.md`, then query the `shadcn`, `heroui-react`, or `kokonutui` MCP before writing any UI component.
- **Specialists (never hand-roll):**
  - Numbers: `@number-flow/react`
  - Icon morphing / motion icons: `@animateicons` (1,500 `lu-*`/`hu-*`), `@lucide-animated`, `@hugeicons-animated`, `@heroicons-animated`, `@itshover`, `morphicons`
  - Toasts: `sileo` or `sonner`
  - Loaders: `loading-dev`
  - Shaders: `@paper-design/shaders-react`
  - Charts: `@evilcharts` / Recharts 3
  - AI Chat / Agent & Business "Show, don't tell" UI: `shadcn` official AI Elements (`Message Scroller`, `Suggestion`, `Questionnaire`, `Confirmation`), `@kokonutui` (`ai-tool-approval`, `metric-card`, `ai-voice`), `@hairline` (`spending-ring`, `hold-to-confirm`, `action-receipt`), `@beautifului` & `@monstarx` (`insight-cards`, `recommendation-card`), `@beui` (`voice-note`), `@assistant-ui` (`@assistant-ui/generative-ui`), or `@json-render/react` / `OpenUI`
- **Custom complex widgets (when no ready component exists):** before writing custom focus/keyboard/drag/pan-zoom/virtualizer logic from scratch (e.g., canvas, timeline, spreadsheet, token input, custom picker), install `@ui-sdk/core` + `@ui-sdk/react` (`ui-sdk.dev`, beta) and add its project skill on demand: `npx skills add vercel-labs/ui --skill ui-sdk`. Style the resulting parts with `DESIGN.md` tokens.
- **Skills to invoke:** `modern-web-guidance`, `apple-design`, `pick-ui-library`, `better-ui`, `transitions-dev`, `interface-review`, `dogfood`.
- **QA gate:** Check `390px`, `768px`, `1440px` in Playwright, verify keyboard focus + `Escape`, optionally use `benjitaylor/agentation` for click-to-fix UI feedback, and run an Opus visual review with screenshots.
