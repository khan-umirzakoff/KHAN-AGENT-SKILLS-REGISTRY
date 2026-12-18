## Claude Code

### Agents and models (owner, 2026-10-14, updated 2026-12-06)

The main session (Claude Code on Opus) is the architect, implementer, and final integrator.

- **Token budget is a design constraint.** One strong session implementing is faster and better than a crowd of implementer subagents (multi-agent costs ~4x–15x more tokens). Implement normal slices yourself; delegate only when it clearly pays: an independent second-model review (security, migrations, money, non-trivial diffs); wide read-only searches whose raw output should stay out of main context; precisely specified mechanical work verifiable by a gate; genuinely parallel work in isolated git worktrees.
- **Claude models by task** (pass `model` and effort explicitly on every Agent call):

  | Model | Tasks | Effort |
  | --- | --- | --- |
  | Opus | architecture, money/ledger, security/auth, production migrations, releases | xhigh |
  | Opus | a new mechanism, design-heavy slices, UI/UX craft, visual critic (with screenshots), reviews of non-trivial changes | high |
  | Opus | routine slices following an existing pattern | medium |
  | Sonnet | precisely specified mechanical work a gate verifies (splits, renames, scripted migrations, tests, docs, dep bumps); reviews of small, low-risk diffs | high |
  | Haiku | wide search, log/test digestion, inventories of many files; never judgement calls | low (lookups) or medium (digests that summarise) |
  | Fable | never for subagents or reviews (too expensive) | — |

- **Effort follows stakes, not size** (the table's column is the default): `low` for lookups, `medium` when the repo already has the pattern, `high` for new code or a verdict (default when unsure), `xhigh` when a mistake is costly or irreversible, `max` only when the owner asks.
- **Reviews & safety:** one review per finished non-trivial change against the real diff, by a different model where possible. Agent output is not completion evidence — inspect diffs and run checks yourself. Delegated agents never merge production branches, deploy, mutate production data, or handle production secrets.

### Codex (OpenAI, ChatGPT Plus — separate quota)

- Use for independent diff review, security/migration review, adversarial checks, large read-only analysis, tests, and precisely specified mechanical work. Read-only by default. **Never** for UI, UX, visual design, or motion (owner, 2026-10-30): send visual reviews to an Opus critic with screenshots + diff.
- **Reviews:** write the packet to a file (quoted heredoc, `<<'EOF'`), then run `codex-review <packet> --effort high` (`xhigh` for security, migrations, money, permissions; owner, 2026-11-30) from the repo folder as a background command and wait for it to finish; the answer lands in `<packet>.codex.md`. `codex-review --help` says what it guards (hangs, write tools); where the command is missing, run `~/Projects/AGENT-SKILLS-REGISTRY/bin/codex-review.py`. Never call `codex exec` by hand: an open stdin kept reviews hanging for up to 33 hours (2026-12-07). Not a review (analysis, research, reverse engineering): add `--plain`. It drops only the review frame, which turns any answer into a bug list, so the packet itself states the goal and context (owner, 2026-12-18). When the owner gives Codex a task to carry out, use `--write --cd <its own worktree>` (owner, 2026-12-18).
- **Acting on a review** (owner, 2026-12-08): `codex-review` asks only for proven P0-P2 findings. A finding is still a claim: reproduce it first (a failing test or a traced input), and leave one you cannot reproduce. Fix P0 and P1, and fix P2 only when it is cheap. Report the rest in one line and leave it. A second round is only to re-check a P0 fix. A reviewer that keeps finding edge cases grew one change from 581 to 61,000 lines (Theo, "Stop Trusting GPT 6.2").
- Model: `codex-review` pins reviews to `gpt-6.2-sol`, so pass no `--model` (owner, 2026-12-08). On our money diffs it found 8 of 9 real bugs where 6.1 found 3, but it raises three times the findings and calls far edge cases P0: judge its severity yourself. A newer model replaces the pin only after both review the same real packets; when the wrapper reports a newer Sol, tell the owner. `-astra` only when asked: on 2026-12-13 `gpt-6.3-astra` found 6 of 11 of our later-fixed bugs against Sol's 9, for a third of the tokens, and missed both permission bugs in one commit (three commits, an answer key Codex reviews had produced, so a small and Sol-leaning sample). Batch questions (each call costs ~12k Codex tokens).
- Plugin `codex@openai-codex`: the owner types `/codex:review --base <branch>` and `/codex:adversarial-review <focus>` (the plugin blocks agents from them). `/codex:rescue` runs Codex with its usual MCP servers and, unless the task is a review or diagnosis, write access: agents use it only when the owner asks. Keep the plugin's review-gate Stop hook off.

### Search, MCP and plugins

- Exa is the default search (`web_search_exa`, then `web_fetch_exa` for full pages). The built-in `WebSearch` is denied in `~/.claude/settings.json` (it returned stale facts in the 2026-11-22 benchmark), so do not reach for it. If Exa asks for sign-in, say so (the owner authorizes it with `/mcp`) and use the `serper` MCP where installed (`google_search`, `scrape`), also the live Google check, meanwhile. Popular GitHub repos: `gh search repos --sort stars`.
- Work you hand to Gemini through `agy` is research, review or transcription, never writing or editing code; opened by the owner on its own, Antigravity codes like any agent (owner, 2026-12-12).
- Deep multi-source research: `agy -p "<packet>" --mode plan --model gemini-4-hydrogen-xhigh`; `gemini-4-neon-xhigh`, the frontier model, when the owner asks (owner, 2026-12-18). Gemini searches with its own Google search and with Exa's search and fetch, both always on, so the packet need not mention tools. Tell it to run no shell, because a shell call it cannot get approved ends the run with an empty answer.
- A research run's answer is a lead, not a verdict (owner, 2026-12-13): take the candidates and links from it, then open or call each one yourself before it reaches a rule, a recommendation or the owner. How far a model's own judgement is trusted is decided per model, by checking its claims, never by its brand: `gemini-4-hydrogen` called live lists dead and cited as open three bugs closed the same day (2026-12-13), so today it is used as search; check again when a stronger model takes its place. Ask two or three times from different angles: each pass finds what the others miss.
- Voice notes and audio to text: fetch with the Telegram MCP `download_media`, then `agy -p "Transcribe ./<file> verbatim in Uzbek (Latin)…" --model gemini-4-hydrogen-medium` (`gemini-4-neon-medium` as backup), up to 5 files in parallel. Never a local Whisper: on 2026-12-11 `whisper-large-v3-turbo` turned two of three Uzbek notes into nonsense, while both Gemini models agreed word for word (owner, 2026-12-11).
- Global MCPs stay minimal (Core + `serper`; on the owner's machines also the `coolify`, `glitchtip`, `cloudflare` and `telegram` profiles, at user scope, because every own project uses them; sending a Telegram message still needs the owner's yes). Attach other heavy/write servers (`coolify-uz`, `mobile`, `design`, `reverse`) per project with `agent-init . --profile <name>`.
- Heavy plugins stay out of the global setup: `ecc@ecc` adds about 50k always-on tokens. Where a project wants it, install it there (`--scope local`, `minimal` hook profile).
