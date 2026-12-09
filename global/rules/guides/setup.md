# New projects, catalogs and MCP profiles

Read when starting a project, when a repo has no catalogs, or when an MCP server is needed that this session has not loaded.

## Bootstrap (owner, 2026-12-02)

- **New projects:** scaffold TypeScript monorepos with `Better-T-Stack` (`bun create better-t-stack@latest`) or multi-language stacks with `Better Fullstack` (`bun create better-fullstack@latest`), then run `agent-init . --stack <web|fullstack|mobile|backend|cloudflare>` (plus `--profile <names>` if needed) to copy `SPEC.md`, the starter `AGENTS.md` and the matching catalogs.
- **Existing repos without local catalogs:** fall back to `~/Projects/AGENT-SKILLS-REGISTRY/templates/{DESIGN.md,UI-CATALOG.md,components.json}` for web/mobile UI, `BACKEND-CATALOG.md` for backend choices and `STACK-HUB.md` for on-demand skills and stack builders, unless the repo's own `AGENTS.md` / `DESIGN.md` defines a different system.

## MCP profiles (owner, 2026-12-02)

- Local-only profiles (on machines that have them) live at `~/.config/khan-agent-profiles/{coolify,coolify-uz,glitchtip,mobile,telegram,design,reverse,cloudflare}.mcp.json`: `mobile` drives iOS simulators, Android emulators and real phones, `design` is Pencil, `reverse` is rea, `coolify-uz` is the third Coolify server.
- When the owner names a server this session has not loaded, or a task needs one, look there before saying it is missing (where the folder is absent, say so rather than guess a config); attach it with `agent-init . --profile <name>` (or `~/Projects/AGENT-SKILLS-REGISTRY/bin/init-project.sh --profile <name>` where `agent-init` is missing; writes git-excluded `.mcp.json` and `.codex/config.toml`) and tell the owner to reload the session. On the owner's machines `coolify`, `glitchtip`, `cloudflare` and `telegram` are attached globally, not per project.

## Error tracking (owner, 2026-12-10)

- Every deployed project reports errors to our GlitchTip, connected by the agent, never by hand: `obs-connect <org> <project> --platform <node|javascript-react|python-django|...> --set <de|khan|uz>:<coolify-app-uuid>:<SENTRY_DSN|VITE_SENTRY_DSN>[:build] --deploy`. It creates the organization, team and project if missing, writes the DSN into each Coolify app opens the project's own topic in the Telegram errors group (bot Sentry Khan, via the relay in `tools/glitchtip-telegram-relay`) and redeploys; a second run changes nothing, and `--dry-run` shows the plan. A browser bundle reads its DSN at build time (`:build`). Give dev and production separate projects (`api`, `api-dev`).
- The code side is the Sentry SDK of the platform with `dsn` from that environment variable; GlitchTip speaks the Sentry protocol, so no GlitchTip-specific package.
