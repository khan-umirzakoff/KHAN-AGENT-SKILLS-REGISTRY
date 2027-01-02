# Per-Project MCP Profiles

Global MCP configs stay lean (Core: `context7`, `exa`, `serper`, `shadcn`, `shadcn-explorer`, `opendesign`, `heroui-react`, `kokonutui`, `playwright`). Heavy or production-write servers live in **local-only profiles** outside git at:

```text
~/.config/khan-agent-profiles/   (chmod 700, never committed)
```

## Available Profiles

| Profile | Servers it attaches | When to attach |
| :--- | :--- | :--- |
| `coolify` | `coolify_khan_write`, `coolify_de_write` | **Global** (Claude user scope, enabled in `~/.codex/config.toml`) on the owner's machines since 2026-12-07: one token reaches every app on its server anyway. Coolify's own MCP (`<server>/mcp`) since 2026-12-28, so it is always as new as the server and runs no local process. On a new laptop `setup-machine` installs the CLI, and the sync timer attaches these servers once the keys have arrived |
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

This adds the selected profiles' servers to Claude Code at local scope (`claude mcp add-json --scope local`, kept in `~/.claude.json` for that folder), never to the repo's `.mcp.json`: APM commits that file. Codex has no local project scope, so the script prints the `-c mcp_servers.<name>.enabled=true` flags to start it with (the servers are defined, disabled, in `~/.codex/config.toml`).

Coolify tokens live in `~/.local/share/coolify-mcp/credentials/<server>-token` (`chmod 600`). The profiles hold the server's URL and a `headersHelper` (`bin/mcp_key.py <name>`; in Codex `http_headers_helper`) that reads the token at each connection, so no agent's settings hold it. A server's MCP is switched on in Settings > Advanced.
