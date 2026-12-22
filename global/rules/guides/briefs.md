# Briefing another agent

For any task handed to another model: a subagent, Codex, `agy`, or a new session. A frontier model does best with the
outcome and its reason, not with a recipe. Every line it must obey takes attention from the task.

- **Write four things:**
  - the outcome, who it serves and why it is legitimate, not the activity: work near security, games or
    others' binaries reads as misuse without its purpose, and the model refuses it (Codex Sol refused CS2 symbol
    naming twice, 2026-12-18, and took the same task once the owner opened with its purpose);
  - the context this task needs: files, evidence, and what was tried or ruled out;
  - hard limits, as "do not";
  - "done when", as a check it can run (a test, a measurement, a hash).
- **Leave out** what the model does unasked: reading code, running tests, taking care. Leave out recipes, step lists,
  style rules and anything `AGENTS.md` already says. A constraint the model would meet anyway still costs task
  success (SustainScore, 2026, on older models). Generic style and process rules were the ones that hurt or did
  nothing, while "do not refactor unrelated code" helped (AWS, 2026; one model, weak statistics).
- **Authorize instead of hedging:** say what it may do without asking, such as running local tests or committing to
  its branch. Keep a stop only for what cannot be undone. Strong "ask first" wording makes Astra stop early (OpenAI,
  2026-09).
- **Set the finish line:** ask for the whole job, including running it, inspecting the result and fixing what fails. A
  "stop for review" step makes it stop after the first pass. Have it report only what a tool result shows, and name
  what it did not verify.
- **For a long unattended run** (OpenAI, "Using GPT-6.3"):
  - say the brief wins where `AGENTS.md` or a skill conflicts with it, since a conflict makes the model pause;
  - if one part is blocked, it finishes the rest and reports the blocker instead of stopping;
  - it commits as it goes, so a run that ends early loses nothing;
  - give a hypothesis as unverified, not as whose idea it was, so it follows the evidence and does not defend the
    guess.
- **Measure before you template:** try a brief against the bare task on a real case before it becomes a template.
- **A step you would ask the owner to do by hand** (owner, 2026-12-21): rotating a token, a sign-in or click in a
  desktop app or the browser, a setting only the owner's accounts reach. Send it first to the owner's Codex desktop
  app: `crosstalk list codex` finds the thread, `crosstalk send codex <thread> '<brief>'` hands it over. It acts with
  the owner's sign-ins and browser, which Codex CLI and the Codex plugin cannot. Ask the owner only for a decision,
  real human help (a code sent to a phone, a payment) or work away from the machine. Install: `setup.md`.

Read 2026-12-18:
- OpenAI, "Rethinking skills and prompts for GPT-6 Astra" and "Using GPT-6.3".
- Anthropic, "Prompting Claude Fable 5" and "Effective context engineering for AI agents".
- arXiv 2604.11088 (rules, AWS), 2601.22047 (SustainScore) and 2602.11988 (AGENTS.md: LLM-written files cost +20%
  and helped nothing, human-written ones helped a little).

## Which Claude model for a subagent (owner, 2026-10-14, updated 2026-12-06)

- **Claude models by task** (pass `model` and effort explicitly on every Agent call):

  | Model | Tasks | Effort |
  | --- | --- | --- |
  | Opus | architecture, money/ledger, permissions, security/auth, production migrations, releases | high |
  | Opus | everything else: new mechanisms, UI/UX craft, visual critic (with screenshots), refactors, routine slices | medium |
  | Sonnet | precisely specified mechanical work a gate verifies (splits, renames, scripted migrations, tests, docs, dep bumps) | high |
  | Haiku | wide search, log/test digestion, inventories of many files; never judgement calls | low (lookups) or medium (digests that summarise) |
  | Fable | never for subagents or reviews (too expensive) | — |

- **Code reviews go to `codex-review`, not to a Claude subagent** (owner, 2026-12-20, retested on the 5.6 models 2026-12-22): of 12 known bugs in our four benchmark commits, per run and with the same review prompt, Opus 5.6 found 6 at medium and 7 at high, Sonnet 5.6 5.5 and 6, against Sol 9 and Helium 11 (one run each). None of 12 Claude runs (5.5 and 5.6) reached the removed-admin permission race or the lock-order deadlock, and Claude found nothing that Sol and Helium together missed. To test a new model or prompt, rerun it: `~/PROJECTS/agent-benchmarks/review-models/` on the MacBook (private). A visual review stays with Opus.
- **Effort follows stakes, not size** (owner, 2026-12-22, for Opus 5.6; the table's column is the default): `low` for lookups, `medium` when unsure, `high` when a mistake is costly or irreversible, `xhigh` only after `high` fell short on that task, `max` only when the owner asks. On Anthropic's FrontierCode 2.0, Opus 5.6 scores 56% at medium and 57.6% at xhigh, against 47% for Opus 5.5 at its best, so the higher levels mostly buy tokens. Codex and Gemini reviews keep their own levels (`codex.md`).
