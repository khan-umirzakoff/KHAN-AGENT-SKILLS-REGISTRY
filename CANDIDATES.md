# Candidate ideas

Ideas from outside sources that look useful but have not yet beaten the same task without them. None of this is loaded
into an agent's context. A candidate moves into a rule or guide only after a test shows it helps (`guides/registry.md`),
and leaves this file either way; its source stays in `SOURCES.md`.

Status: `untested`, `testing (where)`, `rejected (date, why)`.

## Tests that catch more bugs

| Idea | Source | How to test it | Status |
| --- | --- | --- | --- |
| A refused step asserts its refusal (error or status, state unchanged); inputs include zero, a negative, a fraction and a value past each limit | 100x `properties.md` | Tests written with and without the line on one money module; count planted bugs caught (`scripts/mutate`) | untested |
| Ask "what if this runs twice, or stops halfway?" for payments, webhooks and imports | pstack `principle-make-operations-idempotent` | Stack benchmark task with a retry or duplicate-callback bug | untested |
| A check goes stale when the code it covers changes: the mutation report keeps a hash of the file | 100x `properties.md` | Mechanical; build only if a stale money test is ever found | untested |
| Name the one fact a change is safe because of, and prove it by running code | pstack `blast-radius` | Stack benchmark, a risky-change task | untested |
| Model a flow's states (payment, stage, queue) and let the library try random orders of events, repeats and stops halfway | Lauren Tan (`/statechart`, TLA+ on state machines) | One payment flow with `hypothesis` `RuleBasedStateMachine`, no new tool: does it find a bug, real or planted, that the existing tests miss | untested |

## Reviews

| Idea | Source | How to test it | Status |
| --- | --- | --- | --- |
| Rejecting a review finding names the test, command or line that refutes it; rejecting more than half means read them again | 100x `100x-judge` | Stack benchmark, a task with a real and a false finding | untested |
| The reviewer shows the command and output that prove each finding | pstack `interrogate` | Model benchmark: count findings that come with a run | untested |
| A review verdict survives a rebase only while `git patch-id --stable` is unchanged | pstack `shipping` | Mechanical; adopt if verdicts are reused across rebases | untested |
| When no second model can review: write the suspicions before running anything, and treat a clean look as suspect | 100x `solo.md` | Same packets as the model benchmark, reviewed by the session itself | untested |
| Check in the log which model actually ran | 100x `PROTOCOL.md` (Cursor substituted a model for 16 helpers) | `codex-review` already logs the model; check the log once per pin change | untested |

## Debugging

| Idea | Source | How to test it | Status |
| --- | --- | --- | --- |
| After two failed fixes that share one premise, test the premise, not a third fix | pstack `principle-attack-the-premise` | Stack benchmark, a bug with a misleading first symptom | untested |
| When evidence refutes a hypothesis, revert what it motivated | pstack `bug-fix` | Stack benchmark | untested |
| Explain a measured number: what bounds it, why not double, what else it could be measuring | pstack `principle-explain-the-number`, `benchmark-checklist` | A performance task | untested |
| Debug from facts, not from the code: collect logs, versions and settings first; compare the broken case with one that works (or fails differently); lay hypotheses against facts in a table and keep only the one every fact fits; a repro counts only if it shows the same signal the user's failure showed | [Cindy Sridharan, "How to effectively debug when you no longer understand the code"](https://copyconstruct.medium.com/how-to-effectively-debug-when-you-no-longer-understand-the-code-bd3dcb2c5f7b) | Three past BeeCRM production bugs whose cause is known, given to a fresh session with and without the line: right cause on the first answer, and time to it | untested |
| Similar errors go into one list and are grouped by cause before any is fixed, so one root fix replaces several patches | Lauren Tan with Matt Pocock (a bot appends findings to a document, read every few days) | The last month of one project's error tracker: how many separate fixes shared a cause | untested |

## Design

| Idea | Source | How to test it | Status |
| --- | --- | --- | --- |
| For an open design: list the ten most common ways to design it, set them aside, build five rough drafts as far from those and from each other as possible behind one switcher, then refine what works | Lauren Tan, 2026-12-16 | One real open screen, drafts made with and without the line; the owner picks blind | untested |

## Choosing libraries

| Idea | Source | How to test it | Status |
| --- | --- | --- | --- |
| For a big choice (a new product's stack, a library that holds money, auth or data, a core part replaced), one Gemini Helium research pass beside the agent's own search | Owner, 2026-12-20; the review benchmark, where a second vendor found bugs the first missed in every run | Three past library decisions: the agent's own search with and without a Helium pass; count good candidates only one side found and whether the pick changes | untested |

## Testing our own rules

| Idea | Source | How to test it | Status |
| --- | --- | --- | --- |
| Same model and task with and without the rule, at least two runs each, and nothing tells the agent it is a test | pstack `eval` playbook | This is the stack benchmark's method | testing (stack benchmark) |
| A judge rates each pair in both orders; a planted-worse control must lose and an identical pair must tie | 100x `evals/PROTOCOL.md` | Use where a test suite cannot grade the result | untested |
| Turn a rule into a check first, then remove the remaining prose and see whether anything gets worse | pstack `no-prose` | Stack benchmark, one rule at a time | untested |
| Count from past transcripts which guides and skills were ever opened; what no session opened is cut or moved | Lauren Tan (step 4 of the agent-text audit) | Mechanical: one read-only pass over the session logs of the last month | untested |

## The codebase as the check

| Idea | Source | How to test it | Status |
| --- | --- | --- | --- |
| A lint allows a code comment only when it links an outside URL (an upstream bug): workaround notes ("the principled fix is X, but a small PR was asked") go stale and mislead later agents. Conflicts with Ponytail's `shortcut:` comments | Lauren Tan on Syntax, "Poteto's secret to quality AI code" | Sort the comments added in the last 50 agent commits of two repos: workaround or stale, restates the code, a real why. Then a stack-benchmark task beside a planted stale workaround comment, with and without the lint | untested |
| A file's suffix says where its code runs (`.hot` per frame, `.server`, `.worker`) and a lint forbids crossing it: no allocation in `.hot`, no `.server` import from client code. The agent reads the boundary from the path; the lint enforces it | Same | In one game: mark the per-frame files, lint allocations there, count what it finds in existing code and the frame-time spikes (p99) before and after. The web half is already framework convention (`server-only`, import contracts) | untested |
| Collect the mistakes agents repeat (owner corrections, review findings, follow-up fixes) and turn each one seen twice into an API that rules it out, a type, a lint whose message names the right way, or a test, in that order; prove each check on the commit that once made the mistake | Lauren Tan (`/correct`; sampling merged PRs) | BeeCRM's past sessions, reviews and fix commits, read-only: list what occurs 2+ times and how many a check could catch; then see whether they recur | untested |
| A map of the app's screens for agents (how a user reaches each one, how to drive it, its traps) beside a small command that starts and drives the app, so the agent checks its own work in the running app. It goes stale and needs upkeep | Lauren Tan (`/create-verification-skill`, the feature map) | BeeCRM web, whose e2e backend, seed and sign-in smoke test exist: one UI task with and without the map; compare time, tokens and what the agent verified itself | untested |

## Where agents run

| Idea | Source | How to test it | Status |
| --- | --- | --- | --- |
| Heavy agent work runs in cloud sessions, each with its own VM, so the laptop's RAM and disk stop being the limit (2026-12-21: 120 MB of disk free, 19 GB of swap) | Same (she moved to Cursor cloud agents) | One crm-backend task in a Claude Code cloud session: does it bring up PostgreSQL 18 and pass `scripts/ci`; its time and cost against the same task run locally | untested |

## Long unattended runs

| Idea | Source | How to test it | Status |
| --- | --- | --- | --- |
| Log every decision with its reason as the run goes | pstack `show-me-your-work` | First real overnight run | untested |
| A green result from before the last change does not count | 100x `standalone/prove-it` | Already implied by "Before you call it done"; check on a real slip | untested |
| The final report is printed from saved evidence, not written from memory | 100x `finish` | First real overnight run | untested |
