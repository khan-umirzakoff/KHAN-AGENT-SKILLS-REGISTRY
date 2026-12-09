# Sources

Outside repos this setup installs or took ideas from: what we took and where it lives, so a source can be rechecked when it changes and is not researched twice. Agents add a line when they adopt, adapt or reject one. Not loaded into any agent's context.

| Source | Status | What we took | Where it lives |
| --- | --- | --- | --- |
| [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail) | Installed (Claude, Codex) | Smallest complete change; terse replies | plugin `ponytail@ponytail`; `core.md` "Libraries, not hand-rolled code" sets where it stops |
| [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | Installed (Claude) | Design director: init, shape, critique, audit, polish; UI edit hook | plugin `impeccable@impeccable`; `guides/ui.md` |
| [openai/codex-plugin-cc](https://github.com/openai/codex-plugin-cc) | Installed (Claude) | `/codex:review`, `/codex:adversarial-review` (owner only), `/codex:rescue` | plugin `codex@openai-codex`; agents review through `bin/codex-review.py` instead |
| [affaan-m/ECC](https://github.com/affaan-m/ECC) | Per project only | Large agent toolkit; ~50k always-on tokens, so never global | `claude.md` "Heavy plugins" |
| [multica-ai/andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills) | Ideas only (2026-12-07) | Ask when a request is unclear or reads two ways; decide first how to prove it works; failing test before a bug fix. "Simplicity first" and "surgical changes" were already covered by Ponytail | `core.md` "Before coding" |
| [GoogleChrome/modern-web-guidance](https://github.com/GoogleChrome/modern-web-guidance) | Installed skill | Current HTML/CSS/browser-API practice | `core.md` search rules |
| [emilkowalski/skills](https://github.com/emilkowalski/skills) | Installed skills | `apple-design`, `emil-design-eng`, `pick-ui-library`, `animate` | `guides/ui.md` |
| [jakubkrehel/skills](https://github.com/jakubkrehel/skills) | Installed skills | `better-ui`, `better-interface`, `interface-review` | UI reviews |
| [Jakubantalik/transitions.dev](https://github.com/Jakubantalik/transitions.dev) | Installed skills | `transitions-dev`, `transitions-polish` | motion work |
| [vercel-labs/skills](https://github.com/vercel-labs/skills) | Installed skill and CLI | `find-skills`; `npx skills add` installs every skill | `setup-machine.py` |
| [AmanVarshney01/create-better-t-stack](https://github.com/AmanVarshney01/create-better-t-stack), [Marve10s/Better-Fullstack](https://github.com/Marve10s/Better-Fullstack) | Used to scaffold | New TypeScript and multi-language projects | `guides/setup.md` |
| [openai/codex](https://github.com/openai/codex/blob/main/codex-rs/prompts/templates/review/rubric.md) review rubric | Ideas only (2026-12-08) | A finding must be provable in the code and caused by the change; no findings beats padding | `bin/codex-review.py` prompt; `claude.md` "Acting on a review" |
| [DeadInternetStudios/100x-engineer-skill](https://github.com/DeadInternetStudios/100x-engineer-skill) | Ideas only (2026-12-09) | A check counts once it has failed on a planted bug, and covers the refused steps. Not installed: a run takes hours and five judge rounds, is built for new prototypes, and has no published score | `core.md` "A test that can fail" |
| [masonator/coolify-mcp](https://www.npmjs.com/package/@masonator/coolify-mcp) | Installed MCP | Coolify tools; its `readOnlyHint` list is what reviewers get | profiles; `bin/codex-review.py` |
| [google/artemis](https://github.com/google/artemis) | Candidate, untested (2026-12-09) | Agent-driven end-to-end checks on a real Android device, beside `mobile-mcp`. Read only: Apache-2.0, Android only, needs its own model key, no release, quiet since 2026-10-01; its installer writes global MCP and rules, so project scope only | `stacks/mobile-expo.md` |
| [joshrotenberg/cratesio-mcp](https://github.com/joshrotenberg/cratesio-mcp), [lib.rs](https://lib.rs) | Installed MCP, per project (2026-12-10) | Choosing a Rust crate: search, compare, alternatives, health, OSV audit, exact-version docs.rs items; always the latest release. lib.rs ranks by quality, not downloads, and refuses plain `curl`: read it with `web_fetch_exa` | a project's `.mcp.json`, through a wrapper that builds it once and upgrades it in the background |
