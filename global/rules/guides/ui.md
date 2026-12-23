# Web and mobile UI rules

Read before any web or mobile UI work: a screen, a component, UI copy, motion. A repo's own `DESIGN.md` / `UI-CATALOG.md` decides the libraries and the look where it says otherwise; the copy rules and the checks always hold.

## The goal (owner, 2026-12-20)

Every screen should feel effortless to a first-time user and look award-level, so the viewer says "wow". Explain visually wherever a picture, a number in motion, a diagram or a live preview can carry it; use words only where nothing visual can. Today's niche leaders show which flows users already know, not the bar for the look: many of them look dated, so take their most convenient flow and design it to the level of the best current work. Bold and distinctive is the aim; what to avoid is the generic AI look (the same purple gradients, glass cards and stock layouts everywhere), not ambition.

## Libraries and the design flow (owner, 2026-12-06)

- Native browser widgets (`<input type="date">`, `<select>`, `alert()`, `confirm()`) do not produce quality design. Where design matters, pick the right library: the one the repo's `DESIGN.md` / `UI-CATALOG.md` names, else the best vetted one (the `pick-ui-library` skill where installed). Where design does not matter (the repo or the owner says so, or it is a throwaway internal tool), native browser features are the right, cheap choice.
- **Components give behaviour, not the look:** take them from our libraries (`UI-CATALOG.md`, the `shadcn` search) and dress them in the repo's own `DESIGN.md`; a library's default look is not a design. Take a drawer, toast, rolling number, chart, icon or animation from the catalog too; its "Small moments" lists the pieces that make a price, a card form, an SMS code or a headline feel alive, with their traps.
- `impeccable` (where installed) checks finished work: `critique` and `audit`, fix what they rank first, then `polish`. Its hook checks every UI file edit on its own; treat its findings like failing tests. It does not choose the look: in our test its own design flow gave the weakest screen at twice the price.
- Before calling a visual web change done: check `390px`, `768px` and `1440px`, keyboard focus and `Escape`.
- **One command shows a screen** (owner, 2026-12-22): a web app we support has Playwright steps that start it, sign in, open each main screen and save it at both widths, shared with the e2e tests so they never go stale (BeeCRM web: `e2e/screens.ts`, `bun run e2e screens`). The first agent that has to find its way to a screen by hand adds the step. The same check then cost a third as much and took under half the time; a written map with two stale lines saved less and led agents wrong.

## A new look (owner, 2026-12-23)

For a product with no `DESIGN.md` of its own (a copy of the registry's old default, "Consumer Tactile Minimalism", does not count), a public page, or a redesign; not for a fix or one more screen of an app that has its look. The usual result (a tidy list in rounded white cards, a flat colour, no picture) is a fail even when nothing is wrong with it. This costs two to three times a plain build, and the owner wants it: right the first time is cheaper than redoing slop, so no step is dropped to save time.

1. **One idea from the subject's own world** (its material, tools, light, gestures) carries the first screen, and the main task happens inside that idea, not in a form beside a decoration. It comes from this product, never from one site or one of our other products: a single reference turns every project into its copy. Everything else stays quiet.
2. **Look before drawing.** Open two or three award-level sites of the last year (awwwards.com, godly.website) near this kind of product and take a relationship (scale, rhythm, how a picture meets type), never the look itself.
3. **Choose between pictures, not words.** Make three first screens as images, each from a different idea and far from the usual generated looks (cream with a serif, near-black with one neon, rounded white cards on a tint, a photo on the right half). Keep the one both most memorable and clearest, and build it as real code with live text; the image is a direction, its invented content is not.
4. **Real material:** photographs, objects, textures or 3D made for this product; no stock-like portrait, no grey placeholder, no icon where a picture belongs. Type with a voice that supports the language (check oʻ, gʻ, Cyrillic). Two image generators, each with its own quota, so when one is used up take the other before giving up the material: `codex exec --skip-git-repo-check -s workspace-write '<prompt>. Use your built-in image generation only, save as <file>' < /dev/null` and `agy -p '<prompt>. Use the image generator only, save as <file>' --model gemini-helium-medium --dangerously-skip-permissions`, both run in an empty folder; without "only" the second one quietly draws a substitute in code. Heavy parts load after the text and numbers, so a slow phone is not left waiting.
5. **One signature moment of motion** that explains something (the choice becoming the result), smooth on a phone, off under reduced motion.
6. **Then take away** every line, label, badge, border and icon whose absence nobody would notice.
7. **The chosen picture is a contract.** An idea dies in small trades made while coding: photographed rice and bricks became toy shapes because falling 3D pieces were wanted, and the screen looked like any AI's. Before coding, write down the five things that make the picture strong (material, scale, light, overlap, type) and pick the technique that keeps them; an effect or library that costs one of them is the wrong one. After every visual step put your screenshot beside the picture at the same size: what became poorer is the next fix.
8. **The idea reaches every screen.** A chart, list or form that could sit in any other product is unfinished; carry the same world into it as quietly as the task allows.
9. **A fresh judge, no scores** (a judge gave 8.2 of 10 to a page whose lower half it called generic, and the work stopped there): a subagent that sees only unlabelled, shuffled images, yours at `390px` and `1440px` through the whole flow, the chosen picture and two of the sites from step 2, ranks them by craft and names what looks like a template or AI-made, crowded or unclear. Done when yours is not below the picture and nothing in it is called generic, judged again after the last fix; after three rounds stop and report what is still weaker than the sites. A material you had to replace (an image quota ran out, a licence) goes in the first line of the report.
10. **Write the look down** in the repo's `DESIGN.md` (the idea, colours, type, shapes, motion), so the next screen continues it.

## A prototype, mock or screenshot (owner, 2026-12-12)

It shows intent, not a spec: build what it reaches for (layout, placement, sheets, flow, feel) better, with our libraries, tokens and motion; never its code, styles, icons or mock data. Where real data or a better pattern disagrees, keep the intent and name the change in one line.

## UI copy (owner, 2026-11-20)

Understood at a glance by an ordinary person; few words, zero technical jargon.

- Empty states (first use, no results, filtered out): a muted icon, a short title, one line on why it is empty, and the next action (e.g. «Kirim qo'shish»). Never a blank area; never a paragraph.
- Missing setup (owner, 2026-12-21): where a figure or feature cannot work until something is set up (a link, a rule, a connection), the screen says on the spot what is missing and gives the one button that fixes it, or makes it a required step first. A silent zero or empty card reads as broken, and users stop trusting the whole product. Show 0 only for a real zero; a value not set reads as words in normal text with its action («Plan yo'q · Plan tuzish»), never a lone dash or a fake 0: testers missed the dash.
- Errors: state what failed and what to do next in plain words. Form errors sit under the field that caused them and mark it; toasts are for results of background or server actions.
- Explanations (owner, 2026-12-21): the screen shows what most users need to act and puts the rest one tap away, since most users never open a tip (NN/g). Always visible: limits and formats, money, what a deletion removes, consent, risky toggles, errors. A tooltip (hover and keyboard focus, one short line, no links) only names an icon-only control. An «i» toggletip (click or tap, so touch and screen readers reach it) holds the secondary why/how: why a field is asked, how a figure is counted, what a term means, in one or two sentences. Longer help opens a side panel or a docs link, never a modal. Fix an unclear label before adding a tip: an «i» on every field is noise. Use the library's Tooltip and Popover, never `title=`, so `Escape` closes them and the pointer can rest on them (WCAG 1.4.13).

## Show, don't tell (owner, 2026-11-23)

Goal: every screen or card is understood in **3 seconds** without reading prose.

- Turn numbers inside sentences into visual form: rolling figures (`NumberFlow`), bars, rings, logos, flags.
- Never show technical strings (raw URLs, UUIDs, UTM params) on screen.
- Never show blank white waits: render calm skeletons or lightweight loaders (`loading.dev`). A skeleton takes the loaded block's exact size and layout (measured with `boneyard-js`, never a guessed height), or the screen jumps when data lands.
- **In an app used every day the wow is continuity, not decoration** (owner, 2026-12-23): nothing appears from nowhere. What opens grows out of what was pressed and folds back into it, what was added lands in its place, what was deleted leaves from its place; one object changing shape explains itself without words. Quick (under half a second), never makes the user wait, can be interrupted. Take the shared-element feature of the motion library or the browser (`layoutId` in Motion, View Transitions) before computing positions yourself: our test run hand-wrote 200 lines for it.
- Motion explains state changes: spring physics, short, interruptible, and disabled under `prefers-reduced-motion`.
- **Open choices are shown before they are built:** when a screen's look or a component is still undecided, put two or three candidates side by side on one throwaway page, built from real library components with our real content, logos and numbers, and send screenshots at `390px` and `1440px` with one line each on what it gives and costs. A picture drawn from imagination only sets the direction of a new look (above); it invents content, so the choice between real components is made on real ones. Link live demos rather than redrawing them, and build out only the one chosen. Skip this when `DESIGN.md` already settles the choice.
