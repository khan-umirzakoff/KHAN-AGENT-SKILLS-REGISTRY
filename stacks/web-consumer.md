# Stack: Consumer Web App (Next.js / TanStack Start)

- **Foundation:** `shadcn/ui` on Base UI (`Luma` or `Maia` soft-rounded preset) **or** `HeroUI v3` (Tailwind v4 + React Aria). Add `@animate-ui` for drop-in spring primitives.
- **Component discovery:** Read `DESIGN.md` and `UI-CATALOG.md`, then query the `shadcn`, `heroui-react`, or `kokonutui` MCP before writing any UI component.
- **Specialists (never hand-roll):**
  - Numbers: `@number-flow/react`
  - Icon morphing / motion icons: `morphicons`, `@lucide-animated`
  - Toasts: `sileo` or `sonner`
  - Loaders: `loading-dev`
  - Shaders: `@paper-design/shaders-react`
  - Charts: `@evilcharts` / Recharts 3
- **Skills to invoke:** `modern-web-guidance`, `apple-design`, `pick-ui-library`, `better-ui`, `transitions-dev`, `interface-review`, `dogfood`.
- **QA gate:** Check `390px`, `768px`, `1440px` in Playwright, verify keyboard focus + `Escape`, and run an Opus visual review with screenshots.
