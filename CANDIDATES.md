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

## Interfaces people find easy

| Idea | Source | How to test it | Status |
| --- | --- | --- | --- |
| A short "Easy to use" section in `guides/ui.md`, from what Apple's and Google's guidelines share and the guide lacks: undo instead of a confirmation, which stays for what cannot be undone; every screen shows where I am and how to get out; one main action, the most visible thing on the screen; familiar controls stay where users expect them and the bold idea lives in content; a press answers at once; touch targets of 44px or more; text survives a larger system size | `apple-design` section 16 (already installed, opened in 2 of 72 UI sessions in 31 days), Apple HIG, Material 3 | One everyday app task, two runs with and two without; the same user steps walked at `390px` (mistakes, dead ends, steps), then the owner picks blind | untested |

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

## The codebase as the check

| Idea | Source | How to test it | Status |
| --- | --- | --- | --- |
| A lint allows a code comment only when it links an outside URL (an upstream bug): workaround notes ("the principled fix is X, but a small PR was asked") go stale and mislead later agents. Conflicts with Ponytail's `shortcut:` comments | Lauren Tan on Syntax, "Poteto's secret to quality AI code" | Sort the comments added in the last 50 agent commits of two repos: workaround or stale, restates the code, a real why. Then a stack-benchmark task beside a planted stale workaround comment, with and without the lint | untested |
| A file's suffix says where its code runs (`.hot` per frame, `.server`, `.worker`) and a lint forbids crossing it: no allocation in `.hot`, no `.server` import from client code. The agent reads the boundary from the path; the lint enforces it | Same | In one game: mark the per-frame files, lint allocations there, count what it finds in existing code and the frame-time spikes (p99) before and after. The web half is already framework convention (`server-only`, import contracts) | untested |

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

## Interface

| Idea | Source | How to test it | Status |
| --- | --- | --- | --- |
| Split a finished picture into layers with the hidden parts filled in, so its objects move in depth and its lettering becomes live text | [Ideogram 4.6 Layerize](https://ideogram.ai/models/ideogram-4.6-layerize/), API, $0.04 an image + $0.03 a layer (2026-12-22); Qwen-Image-Layered as the other one | One invitation cover: layers against separately generated objects cut out by us; check edges, shadows, oʻ and gʻ | untested, needs a paid key |
