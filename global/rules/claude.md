## Claude Code

### Agents and models (owner, 2026-10-14, updated 2026-12-06)

The main session (Claude Code on Opus) is the architect, implementer, and final integrator.

- **Token budget is a design constraint.** One strong session implementing is faster and better than a crowd of implementer subagents (multi-agent costs ~4x–15x more tokens). Implement normal slices yourself; delegate only when it clearly pays: an independent second-model review (security, migrations, money, non-trivial diffs); wide read-only searches whose raw output should stay out of main context; precisely specified mechanical work verifiable by a gate; genuinely parallel work in isolated git worktrees.
- **Reviews & safety:** one review per finished non-trivial change against the real diff, by a different model where possible (re-checks: `guides/codex.md`). Agent output is not completion evidence — inspect diffs and run checks yourself. Delegated agents never merge production branches, deploy, mutate production data, or handle production secrets.

### Search

- Exa is the default search (`web_search_exa`, then `web_fetch_exa` for full pages). The built-in `WebSearch` is denied in `~/.claude/settings.json` (it returned stale facts in the 2026-11-22 benchmark), so do not reach for it. If Exa asks for sign-in, say so (the owner authorizes it with `/mcp`) and use the `serper` MCP where installed (`google_search`, `scrape`), also the live Google check, meanwhile. Popular GitHub repos: `gh search repos --sort stars`.
