# Per-Project MCP Profiles

Global MCP configs stay lean (Core: `context7`, `exa`, `serper`, `serena`, `shadcn`, `heroui-react`, `kokonutui`, `playwright`). Heavy or production-write servers live in **local-only profiles** outside git at:

```text
~/.config/khan-agent-profiles/   (chmod 700, never committed)
```

## Available Profiles

| Profile | Servers attached to project `.mcp.json` | When to attach |
| :--- | :--- | :--- |
| `coolify` | `coolify_uz_write`, `coolify_de_write`, `coolify_khan_write`, `glitchtip` | Repos deployed to Coolify / monitored in GlitchTip |
| `mobile` | `mobile-mcp` | Expo / React Native / iOS / Android repos |
| `telegram` | `telegram_readonly`, `telegram_help` | Telegram bot / Mini App / automation repos |
| `design` | `pencil` | Repos using Pencil / OpenPencil MCP |
| `reverse` | `rea` | Reverse-engineering sessions |
| `cloudflare` | `cloudflare` (`https://mcp.cloudflare.com/mcp`, native Code Mode!) | Cloudflare Workers / Pages / R2 / D1 / DO repos |

## Usage

```bash
~/Projects/AGENT-SKILLS-REGISTRY/bin/init-project.sh /path/to/repo --profile coolify,design
```

This merges the selected profiles into `<repo>/.mcp.json` (and ensures `.mcp.json` is added to `.git/info/exclude` so local credentials/endpoints are never accidentally committed!).
