# Web and mobile UI rules

Read before any web or mobile UI work: a screen, a component, UI copy, motion. A repo's own `DESIGN.md` / `UI-CATALOG.md` decides the libraries and the look where it says otherwise; the copy rules and the checks always hold.

## Libraries and the design flow (owner, 2026-12-06)

- Native browser widgets (`<input type="date">`, `<select>`, `alert()`, `confirm()`) do not produce quality design. Where design matters, pick the right library: the one the repo's `DESIGN.md` / `UI-CATALOG.md` names, else the best vetted one (the `pick-ui-library` skill where installed). Where design does not matter (the repo or the owner says so, or it is a throwaway internal tool), native browser features are the right, cheap choice.
- **Frontend design work** (a new screen, a redesign, the UI of an old project): components come from our libraries (`UI-CATALOG.md`, the `shadcn` search) and the look from the repo's `DESIGN.md`; `impeccable` (where installed) is the design director on top of them, never a reason to hand-roll a component. Once per project: `/impeccable init` (writes `PRODUCT.md`); where there is no `DESIGN.md` yet, `/impeccable document` writes one from the code; never let it replace an existing one. Before a new screen: `shape`. Before calling UI work done: `critique` and `audit`, fix what they rank first, then `polish`. When a fix calls for a drawer, toast, rolling number, chart, icon or animation, take it from the catalog. Its hook checks every UI file edit on its own; treat its findings like failing tests.
- Before calling a visual web change done: check `390px`, `768px` and `1440px`, keyboard focus and `Escape`.

## A prototype, mock or screenshot handed over (owner, 2026-12-12)

A rough prototype (often AI-generated), a mock or a screenshot from the owner or a client shows *intent*, not a spec. Read what it is trying to achieve (layout, where each control sits, what opens as a sheet, the order a user moves in, the feel) and build that better with our libraries, tokens and motion. Never copy its code, CSS breakage, hand-drawn icons or mock data; its prices, names and numbers are placeholders until real data replaces them. Where its idea is unclear, clashes with real data, or a better pattern exists, keep the intent, build the better one, and name the change in one line. Benchmark 2026-12-12 (10 Sonnet runs, plan and build, with and without a `DESIGN.md`): every run kept the intent and dropped the mock data, fake features and copied styles, but only 2 of 9 opened this guide; the project's own docs and real data carried it, so keep `DESIGN.md` and the data files current.

## UI copy (owner, 2026-11-20)

Understood at a glance by an ordinary person; few words, zero technical jargon.

- Empty states (first use, no results, filtered out): a muted icon, a short title, one line on why it is empty, and the next action (e.g. «Kirim qo'shish»). Never a blank area; never a paragraph.
- Errors: state what failed and what to do next in plain words. Form errors sit under the field that caused them and mark it; toasts are for results of background or server actions.
- Explanations: keep them short. Money, deletion consequences, legal consent and risky toggles stay visible; only secondary "why/how" context may move behind an info icon.

## Show, don't tell (owner, 2026-11-23)

Goal: every screen or card is understood in **3 seconds** without reading prose.

- Turn numbers inside sentences into visual form: rolling figures (`NumberFlow`), bars, rings, logos, flags.
- Never show technical strings (raw URLs, UUIDs, UTM params) on screen.
- Never show blank white waits: render calm skeletons or lightweight loaders (`loading.dev`).
- Motion explains state changes: spring physics, short, interruptible, and disabled under `prefers-reduced-motion`.
- **Open choices are shown before they are built:** when a screen's look or a component is still undecided, put two or three candidates side by side on one throwaway page, built from real library components with our real content, logos and numbers, and send screenshots at `390px` and `1440px` with one line each on what it gives and costs. Never a picture a design tool drew from imagination: it invents content and looks generic. Link live demos rather than redrawing them, and build out only the one chosen. Skip this when `DESIGN.md` already settles the choice.
- Aesthetic default (unless repo `DESIGN.md` says otherwise): consumer-grade, tactile, large soft corners (`rounded-3xl`, pill CTAs), few deliberate elements — never boxy `1px` admin-panel grids.
