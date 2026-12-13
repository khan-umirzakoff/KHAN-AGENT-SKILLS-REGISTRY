# Choosing a library, tool or engine add-on

Read when the search of `core.md` reaches "the live registry": these sources rank or hand-pick, which a plain registry search does not. Each was called and checked on 2026-12-13. A list gives candidates, never the verdict: check the pick yourself (last release, open issues, licence, fit; the deprecated and advisory call is in `core.md`), and look further when it holds no good fit.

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
