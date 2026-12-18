# Briefing another agent

For any task handed to another model: a subagent, Codex, `agy`, or a new session. A frontier model does best with the
outcome and its reason, not with a recipe. Every line it must obey takes attention from the task.

- **Write four things:**
  - the outcome and who it serves, not the activity;
  - the context this task needs: files, evidence, and what was tried or ruled out;
  - hard limits, as "do not";
  - "done when", as a check it can run (a test, a measurement, a hash).
- **Leave out** what the model does unasked: reading code, running tests, taking care. Leave out recipes, step lists,
  style rules and anything `AGENTS.md` already says. A constraint the model would meet anyway still costs task
  success (SustainScore, 2026). In 5,000 coding-agent runs, every helpful rule was a "do not" and every harmful one a
  "do" (AWS, 2026).
- **Authorize instead of hedging:** say what it may do without asking, such as running local tests or committing to
  its branch. Keep a stop only for what cannot be undone. Strong "ask first" wording makes Astra stop early (OpenAI,
  2026-12).
- **Set the finish line:** ask for the whole job, including running it, inspecting the result and fixing what fails. A
  "stop for review" step makes it stop after the first pass. Have it report only what a tool result shows, and name
  what it did not verify.
- **Measure before you template:** try a brief against the bare task on a real case before it becomes a template.

Read 2026-12-18:
- OpenAI, "Rethinking skills and prompts for GPT-6 Astra" and "Using GPT-6.3".
- Anthropic, "Prompting Claude Fable 5" and "Effective context engineering for AI agents".
- arXiv 2604.11088 (rules, AWS), 2601.22047 (SustainScore) and 2602.11988 (AGENTS.md: +20% cost, no gain in success).
