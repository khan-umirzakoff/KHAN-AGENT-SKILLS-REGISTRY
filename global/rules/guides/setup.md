# New projects, catalogs and MCP profiles

Read when starting a project, when a repo has no catalogs, or when an MCP server is needed that this session has not loaded.

## Bootstrap (owner, 2026-12-02)

- **New projects:** scaffold TypeScript monorepos with `Better-T-Stack` (`bun create better-t-stack@latest`) or multi-language stacks with `Better Fullstack` (`bun create better-fullstack@latest`), then run `agent-init . --stack <web|fullstack|mobile|backend|cloudflare>` (plus `--profile <names>` if needed) to copy `SPEC.md`, the starter `AGENTS.md` and the matching catalogs.
- **Existing repos without local catalogs:** fall back to `~/Projects/AGENT-SKILLS-REGISTRY/templates/{DESIGN.md,UI-CATALOG.md,components.json}` for web/mobile UI, `BACKEND-CATALOG.md` for backend choices and `STACK-HUB.md` for on-demand skills and stack builders, unless the repo's own `AGENTS.md` / `DESIGN.md` defines a different system.

## MCP profiles (owner, 2026-12-02)

- Local-only profiles (on machines that have them) live at `~/.config/khan-agent-profiles/{coolify,coolify-uz,glitchtip,mobile,telegram,design,reverse,cloudflare}.mcp.json`: `mobile` drives iOS simulators, Android emulators and real phones, `design` is Pencil, `reverse` is rea, `coolify-uz` is the third Coolify server.
- When the owner names a server this session has not loaded, or a task needs one, look there before saying it is missing (where the folder is absent, say so rather than guess a config); attach it with `agent-init . --profile <name>` (writes git-excluded `.mcp.json` and `.codex/config.toml`) and tell the owner to reload the session. On the owner's machines `coolify`, `glitchtip`, `cloudflare` and `telegram` are attached globally, not per project.
- Claude Code defers tool schemas and filters multi-step tool output in code: `ENABLE_TOOL_SEARCH=auto` and `CLAUDE_CODE_EXPERIMENTAL_CODE_MODE=1` are set in the Mac's `~/.claude/settings.json`.
