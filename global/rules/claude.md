## Claude Code Orchestration & Tools

### Agent orchestration (owner, 2026-10-14, updated 2026-12-06)

The main session (Claude Code on Opus) is the architect, implementer, and final integrator.

- **Token budget is a design constraint.** One strong session implementing is faster and better than a crowd of implementer subagents (multi-agent costs ~4x–15x more tokens). Implement normal slices yourself; delegate only when it clearly pays:
  - independent second-model review (security, migrations, money, non-trivial diffs);
  - wide read-only searches whose raw output should stay out of main context;
  - precisely specified mechanical work verifiable by a gate;
  - genuinely parallel work in isolated git worktrees.
- **Claude models by task** (pass `model` and effort explicitly on every Agent call):

  | Model | Tasks | Effort |
  | --- | --- | --- |
  | Opus | architecture, money/ledger, security/auth, production migrations, releases | xhigh |
  | Opus | a new mechanism, design-heavy slices, UI/UX craft, visual critic (with screenshots), reviews of non-trivial changes | high |
  | Opus | routine slices following an existing pattern | medium |
  | Sonnet | precisely specified mechanical work a gate verifies (splits, renames, scripted migrations, tests, docs, dep bumps); reviews of small, low-risk diffs | high |
  | Haiku | wide search, log/test digestion, inventories of many files; never judgement calls | low (lookups) or medium (digests that summarise) |
  | Fable | never for subagents or reviews (too expensive) | — |

- **Effort by stakes, not by size:** `low` when the answer is looked up, not reasoned; `medium` when a clear pattern already exists in the repo; `high` whenever new code or a verdict is produced (the default when unsure); `xhigh` when a mistake is expensive or cannot be undone (money, auth, live data, releases); `max` only when the owner asks.
- **Codex delegation (OpenAI, ChatGPT Plus — separate quota):**
  - Use for independent diff review, security/migration review, adversarial checks, large read-only analysis, tests, and precisely specified mechanical work. Read-only by default.
  - **Never** use Codex for UI, UX, visual design, or motion (owner, 2026-10-30): send visual reviews to an Opus critic with screenshots + diff.
  - Plugin `codex@openai-codex`: the owner types `/codex:review --base <branch>` and `/codex:adversarial-review <focus>` (the plugin blocks agents from them). `/codex:rescue` runs Codex with its usual MCP servers and, unless the task is a review or diagnosis, write access: agents use it only when the owner asks. Keep the plugin's review-gate Stop hook off.
  - Agents: write the packet to a file (quoted heredoc, `<<'EOF'`), then run `codex-review <packet> --effort high` (`xhigh` for security, migrations, money, permissions; owner, 2026-11-30) from the repo folder (or with `--cd <dir>`) as a background command and wait for it to finish; the answer lands in `<packet>.codex.md`. Where `codex-review` is missing, run `~/Projects/AGENT-SKILLS-REGISTRY/bin/codex-review.py`. It feeds the packet from the file, keeps Codex's MCP servers and plugins for context (Coolify and Cloudflare with their reading tools only, for that run; normal Codex keeps full access), a read-only shell and a read-only instruction above the packet, checks the folder and the sign-in, and stops a run that prints nothing for 15 minutes. Never call `codex exec` by hand: an open stdin kept reviews hanging for up to 33 hours (2026-12-07).
  - Model: newest `-sol` default (pass no `-m`); newest `-astra` only when asked or for high-stakes reviews while Plus limits allow (check `~/.codex/models_cache.json`). Batch questions (each call costs ~12k Codex tokens).
- **Reviews & safety:** one review per finished non-trivial change against the real diff, by a different model where possible. Agent output is not completion evidence — inspect diffs and run checks yourself. Delegated agents never merge production branches, deploy, mutate production data, or handle production secrets.

### Web search

- Exa is the default search. The built-in `WebSearch` is denied in `~/.claude/settings.json` (benchmark 2026-11-22: WebSearch 1/9 fresh facts, Exa 9/9), so do not reach for it.
- Primary: Exa (`web_search_exa`, then `web_fetch_exa` for full pages). If Exa asks for sign-in, say so (the owner authorizes it with `/mcp`) and use the backup meanwhile.
- Backup & live Google check: `serper` MCP where installed (`google_search`, `scrape`).
- Deep multi-source research: `agy -p "<packet>" --mode plan --model gemini-4-hydrogen-xhigh` with `--settings '{"permissions":{"allow":["mcp(exa/web_search_exa)","mcp(exa/web_fetch_exa)"]}}'` (owner, 2026-11-30).
- Popular GitHub repos: `gh search repos --sort stars`.

### MCP & Code Mode

- Global MCPs stay minimal (Core + `serper` + `serena`; on the owner's machines also the `coolify`, `glitchtip`, `cloudflare` and `telegram` profiles, at user scope, because every own project uses them; sending a Telegram message still needs the owner's yes). Attach other heavy/write servers (`coolify-uz`, `mobile`, `design`, `reverse`) per project via `~/Projects/AGENT-SKILLS-REGISTRY/bin/init-project.sh --profile <name>`.
- Heavy plugins stay out of the global setup: `ecc@ecc` adds about 50k always-on tokens. Where a project wants it, install it there (`--scope local`, `minimal` hook profile).
- `ENABLE_TOOL_SEARCH=auto` and `CLAUDE_CODE_EXPERIMENTAL_CODE_MODE=1` are enabled in the Mac's `~/.claude/settings.json` to defer schemas and filter multi-step tool outputs in JS before returning to context.

### Sync note

- Generated from `~/Projects/AGENT-SKILLS-REGISTRY/global/rules/{core,claude}.md` via `bin/sync.sh`. Edit source files there, not `~/.claude/CLAUDE.md` directly. Keep secrets and private hostnames out.
