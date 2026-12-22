# Frontend: decide every part before the first line

Read before starting a frontend, or before giving an existing one a part it lacks (a router, a data layer, a table, languages, offline). How to search and judge a candidate is in `libraries.md`; the look and the components are in `ui.md`.

## The target (owner, 2026-12-23)

Each part in the table below is filled by the best current solution **for this product**, or left out on purpose because the product does not need it. Not by the first library that comes to mind: memory is months old, and in our test every new page took the same one without a look at another. Choosing well takes longer and the owner wants it: a sound first build is cheaper than redoing slop. In a blind comparison of the same shop built both ways, the one with chosen parts won: its backend plugs in through one setting, and its tests cover what matters.

- **In an existing app its own choice wins.** A second router, form library or component set costs more than the imperfect one already there; choose only the missing part.
- **Look as hard as the choice is hard to undo.** The parts marked ● reach most files, so compare two or three real candidates, one of them outside your habit, on today's facts: the live version, the current docs, what the product needs. The rest take one check that the pick is alive and fits.
- **A pre-release in a ● part is a named risk:** check what the pick itself pulls in (our test shop came to rest on a release-candidate server), and take the stable one unless the gain is worth the upgrades.
- **Write it down before coding**, in `SPEC.md` "Stack": one line a part with the pick and why, for ● also the runner-up and what would change the answer. That is the plan the code follows, not a report: a page at most.
- **Take the smallest set that covers the need.** A part the framework already does gets no library, and a small tool behind a login skips most of the table.

## The parts

"Start from" is a shortlist reviewed in 2026-12, never the verdict: check it, and look further when none fits.

| Part | What decides it | Start from |
| --- | --- | --- |
| ● Rendering and framework | Per route, not per app: must search engines read it, does it change per user, how slow is the phone. Public content → HTML from the server or the build; behind a login → a client app is enough | TanStack Start, Next.js, Astro (mostly content), React Router; Vite + TanStack Router (all behind a login) |
| ● Hosting | What the rendering needs (static files, an edge worker, a Node server) and how it is billed | Cloudflare, our Coolify |
| ● Component foundation and look | The feel the product needs and the hardest widget it has (date range, combobox, table); one per app | `UI-CATALOG.md` section 1 |
| ● Data and the backend contract | One typed layer between screens and the API, so a mock is swapped for the real one in one place. An API with a spec gets a generated client, never hand-written types | TanStack Query; `orval`, `@hey-api/openapi-ts`, oRPC (own TypeScript backend); `msw` while there is no backend |
| ● Languages | More than one now or soon: texts, dates, money and URLs go through the library from the first screen, since adding it later touches every file | Paraglide, `next-intl`, `i18next` |
| ● Sign-in and roles | Who sees which route, checked on the server; the client only hides | The backend's own, Better Auth |
| State | One owner for each value: server data in the query cache, filters, tabs, pages and the open item in the URL, a draft in the form, the rest local. A global store only for what is left | The router's typed search params, `nuqs`; Zustand |
| Forms | One schema gives the types, the messages and the check of what the server returns | TanStack Form, React Hook Form; Zod |
| Tables and long lists | Sorting, filters, paging; hundreds of rows need virtualising | TanStack Table, TanStack Virtual |
| Dates, phone, money input | Time zone, mask, locale. Try a value as people paste it: a phone with `998`, with `+998` and without; a mask that shifts the digits saves a stranger's number | `Intl`, `Temporal`, `date-fns`; the foundation's own date fields |
| Charts, motion, icons, toasts, drag | | `UI-CATALOG.md` |
| Images and fonts | The largest thing on the first screen decides how fast it feels: right size, modern format, reserved space | The framework's own image and font tools |
| Being found | Title, description, canonical, language links, structured data, sitemap | The framework's own metadata |
| Offline and install | Only when people really work without a connection | Serwist, `vite-plugin-pwa` |
| Errors and analytics | A crash reaches us; one screen's crash leaves the rest working | GlitchTip through the Sentry SDK (`setup.md`) |
| Checks | The main paths in a real browser, accessibility, logic | Playwright with `@axe-core/playwright`, Vitest; `add-gates` |

## The shape of the code

- Folders by feature, shared parts beside them; a feature does not reach inside another.
- A screen never knows where its data comes from: no mock array imported in a component.
- Every route has its loading, empty, error and not-found state.
- Heavy parts (charts, editors, maps, the admin side) load only where they are used.
- Speed is checked on the production build at a slow phone's settings: LCP under 2.5 s, INP under 200 ms, CLS under 0.1.
