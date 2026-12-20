# Web and mobile UI rules

Read before any web or mobile UI work: a screen, a component, UI copy, motion. A repo's own `DESIGN.md` / `UI-CATALOG.md` decides the libraries and the look where it says otherwise; the copy rules and the checks always hold.

## The goal (owner, 2026-12-20)

Every screen should feel effortless to a first-time user and make them say "wow". Design from what leads today, not from memory: before a new screen or a redesign, look at how two or three current leaders in that niche solve the same screen (their live product, recent design writing) and take the most convenient flow, then do it better. The "wow" comes from ease, speed and finish (motion, states, details), never from decoration: gradients, glass and effects that do not help the task are the generic AI look.

## Libraries and the design flow (owner, 2026-12-06)

- Native browser widgets (`<input type="date">`, `<select>`, `alert()`, `confirm()`) do not produce quality design. Where design matters, pick the right library: the one the repo's `DESIGN.md` / `UI-CATALOG.md` names, else the best vetted one (the `pick-ui-library` skill where installed). Where design does not matter (the repo or the owner says so, or it is a throwaway internal tool), native browser features are the right, cheap choice.
- **Frontend design work** (a new screen, a redesign, the UI of an old project): components come from our libraries (`UI-CATALOG.md`, the `shadcn` search) and the look from the repo's `DESIGN.md`; `impeccable` (where installed) is the design director on top of them, never a reason to hand-roll a component. Once per project: `/impeccable init` (writes `PRODUCT.md`); where there is no `DESIGN.md` yet, `/impeccable document` writes one from the code; never let it replace an existing one. Before a new screen: `shape`. Before calling UI work done: `critique` and `audit`, fix what they rank first, then `polish`. When a fix calls for a drawer, toast, rolling number, chart, icon or animation, take it from the catalog. Its hook checks every UI file edit on its own; treat its findings like failing tests.
- Before calling a visual web change done: check `390px`, `768px` and `1440px`, keyboard focus and `Escape`.

## A prototype, mock or screenshot (owner, 2026-12-12)

It shows intent, not a spec: build what it reaches for (layout, placement, sheets, flow, feel) better, with our libraries, tokens and motion; never its code, styles, icons or mock data. Where real data or a better pattern disagrees, keep the intent and name the change in one line.

## UI copy (owner, 2026-11-20)

Understood at a glance by an ordinary person; few words, zero technical jargon.

- Empty states (first use, no results, filtered out): a muted icon, a short title, one line on why it is empty, and the next action (e.g. «Kirim qo'shish»). Never a blank area; never a paragraph.
- Errors: state what failed and what to do next in plain words. Form errors sit under the field that caused them and mark it; toasts are for results of background or server actions.
- Explanations: keep them short. Money, deletion consequences, legal consent and risky toggles stay visible; only secondary "why/how" context may move behind an info icon.

## Show, don't tell (owner, 2026-11-23)

Goal: every screen or card is understood in **3 seconds** without reading prose.

- Turn numbers inside sentences into visual form: rolling figures (`NumberFlow`), bars, rings, logos, flags.
- Never show technical strings (raw URLs, UUIDs, UTM params) on screen.
- Never show blank white waits: render calm skeletons or lightweight loaders (`loading.dev`). A skeleton takes the loaded block's exact size and layout (measured with `boneyard-js`, never a guessed height), or the screen jumps when data lands.
- Motion explains state changes: spring physics, short, interruptible, and disabled under `prefers-reduced-motion`.
- **Open choices are shown before they are built:** when a screen's look or a component is still undecided, put two or three candidates side by side on one throwaway page, built from real library components with our real content, logos and numbers, and send screenshots at `390px` and `1440px` with one line each on what it gives and costs. Never a picture a design tool drew from imagination: it invents content and looks generic. Link live demos rather than redrawing them, and build out only the one chosen. Skip this when `DESIGN.md` already settles the choice.
- Aesthetic default (unless repo `DESIGN.md` says otherwise): consumer-grade, tactile, large soft corners (`rounded-3xl`, pill CTAs), few deliberate elements — never boxy `1px` admin-panel grids.
