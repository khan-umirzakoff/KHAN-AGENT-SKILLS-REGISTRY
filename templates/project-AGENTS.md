# Project Agent Instructions

Read `SPEC.md`, `DESIGN.md`, and `UI-CATALOG.md` before writing code.

## Non-Negotiable Workflow

1. **Research first:** verify installed package versions via `context7`, current docs via Exa/Serper, and HTML/CSS/browser APIs via `modern-web-guidance`.
2. **Buy / adapt before build:** pick vetted packages & registries from `UI-CATALOG.md` (via `shadcn`, `heroui-react`, or `kokonutui` MCP). Write custom code only for business-unique rules.
3. **Ponytail discipline:** zero boilerplate wrappers or speculative abstractions in backend/business logic; never fall back to raw native widgets in consumer UI.
4. **Verify before done:**
   - Run typecheck, build, and targeted tests.
   - Verify UI visually in a real browser at `390px`, `768px`, and `1440px` (plus keyboard focus and `Escape`).
   - Run an independent review (Codex for logic/security/migrations; Opus + screenshots for visual craft).
   - End with a 1–2 line summary of anything not checked and any remaining risk.
