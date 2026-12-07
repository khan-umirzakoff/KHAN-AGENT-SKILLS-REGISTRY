# Per-Project MCP Profiles

Global MCP configs stay lean (Core: `context7`, `exa`, `serper`, `serena`, `shadcn`, `shadcn-explorer`, `heroui-react`, `kokonutui`, `playwright`). Heavy or production-write servers live in **local-only profiles** outside git at:

```text
~/.config/khan-agent-profiles/   (chmod 700, never committed)
```

## Available Profiles

| Profile | Servers attached to project `.mcp.json` | When to attach |
| :--- | :--- | :--- |
| `coolify` | `coolify_khan_write`, `coolify_de_write` | **Global** (Claude user scope, enabled in `~/.codex/config.toml`) on the owner's machines since 2026-12-07: one token reaches every app on its server anyway. Runs `@masonator/coolify-mcp@latest` through `npx-mcp`, so it updates itself |
| `coolify-uz` | `coolify_uz_write` | Only when a task needs the uz server (rarely) |
| `glitchtip` | `glitchtip` | **Global**, like `coolify`: errors of every deployed project |
| `mobile` | `mobile-mcp` | Expo / React Native / iOS / Android repos |
| `telegram` | `telegram_shaxsiy`, `telegram_help` | **Global** since 2026-12-07: both are local daemons (launchd), so sessions only connect and add no memory. Codex gets the read-only `enabled_tools` list (the full set is ~46k tokens per server) |
| `design` | `pencil` | Repos using Pencil / OpenPencil MCP |
| `reverse` | `rea` | Reverse-engineering sessions |
| `cloudflare` | `cloudflare` (`https://mcp.cloudflare.com/mcp`, native Code Mode!) | **Global** since 2026-12-07: remote server, no local process. Sign in once (`claude mcp login cloudflare`, `codex mcp login cloudflare`) and pick **Full access** on the consent page |

## Usage

```bash
~/Projects/AGENT-SKILLS-REGISTRY/bin/init-project.sh /path/to/repo --profile coolify,design
```

This merges the selected profiles into `<repo>/.mcp.json` (and ensures `.mcp.json` is added to `.git/info/exclude` so local credentials/endpoints are never accidentally committed!). Desktop worktree sessions read `.mcp.json` from the main checkout, so one file per repo covers them. Where a repo tracks its own `.mcp.json`, add the servers at local scope instead (`claude mcp add-json --scope local <name> '<json>'`).

Coolify tokens live in `~/.local/share/coolify-mcp/credentials/<server>-token` (`chmod 600`) and the profiles point at them with `COOLIFY_ACCESS_TOKEN_FILE`, so the copies in project folders hold a path, never a token.
