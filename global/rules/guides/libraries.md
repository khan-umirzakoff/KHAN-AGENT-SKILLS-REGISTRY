# Choosing a library, tool or engine add-on

## Where to search and how to choose (owner, 2026-12-06)

- **Where, in order:** this repo (`rg`) → the repo's catalogs (`UI-CATALOG.md`, `BACKEND-CATALOG.md`, `DESIGN.md`; else the registry `templates/`) → docs for the **installed version** (`context7`) → the live registry (npm, PyPI, crates) and the ranked sources in `guides/libraries.md` → the web (`Exa` first, `Serper` backup) and GitHub (`gh search repos --sort stars`, `gh search code`). The catalogs are a starting point, not a fence: when they hold no good fit, search the web.
- **Choose** on fit, maintenance (recent release, open issues), docs, licence, dependency weight and adoption **for its niche** (a specialised library can have few stars and still be the best). Take the first that works: **Adopt** as is → **Extend** with a thin wrapper → **Compose** two or three small packages → **Build**, only for logic unique to the project. Pin the version from the live registry and say in one line why a step was skipped. Before pinning a library that is new to the project, one free call answers deprecated, known advisories and licence: `https://api.deps.dev/v3/systems/<npm|pypi|cargo|go>/packages/<name>/versions/<version>`.
- **New is welcome:** prefer the current generation. A beta, even an alpha, from a maker we can trust (a major company, a proven maintainer) beats our own hand-written version when no stable option is as good or it does far more. Never turn it down for its label: pin the exact version and name the pre-release risk in one line.

## Ranked sources

Read when the search reaches "the live registry": these sources rank or hand-pick, which a plain registry search does not. Each was called and checked on 2026-12-13. A list gives candidates, never the verdict: check the pick yourself (last release, open issues, licence, fit; the deprecated and advisory call is above), and look further when it holds no good fit.

| Stack | Ask | What it adds |
| --- | --- | --- |
| JS, TypeScript, web | `https://bestofjs.org/projects.md?tags=<tag>&sort=monthly` | Curated projects by star growth, as plain text |
| Rust | `https://crates.io/api/v1/crates?category=<slug>&sort=recent-downloads` (or `?q=<words>`; send a User-Agent) | What is in real use now |
| Rust | `data/crates.json` of `nicoburns/blessed-rs` | One hand-picked crate per job |
| Python | README of `ml-tooling/best-of-web-python` (290 KB: grep one category) | 590 web libraries ranked by a quality score |
| Bevy | `Assets/` of `bevyengine/bevy-assets` | The official plugin list by topic; check the plugin's Bevy version |
| Godot | `Calinou/awesome-godot`, then `https://godotengine.org/asset-library/api/asset?filter=<words>&godot_version=<x.y>` | Curated add-ons; the asset library's ratings are empty, so judge by update date and the repo |
| Unity | `https://package.openupm.com/-/v1/search?text=<words>` | Open-source packages; no quality signal, check the repo |

Not here on purpose: lists of lists (`sindresorhus/awesome`, `best-of-lists/best-of`), which search already reaches, and npm's own search score, which returns 1 for everything.

## Learning from another project's code (owner, 2026-12-29)

Before porting from a large public repo or copying its architecture, go from the map to the code. All three steps are free and need no key.

1. **One page:** `https://gitdiagram.com/<owner>/<repo>.md` gives the main parts, a Mermaid diagram and links to files. A 404 means nobody has made it yet: opening the page without `.md` in a browser makes it.
2. **How it works inside:** DeepWiki, MCP `https://mcp.deepwiki.com/mcp` (`read_wiki_structure`, `read_wiki_contents`, `ask_wiki_question`).
3. **The code and its tests decide.** Both maps are written by AI and can lag behind the repo: open every file you rely on. Read the licence before copying a line.

Both are outside services: public repos only, and nothing about our own project in a question. "No callers" in a code graph is not proof that code is unused: a framework that calls methods by name (Frappe's `run_method`) hides them from the graph.
