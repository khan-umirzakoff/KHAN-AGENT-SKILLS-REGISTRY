# Stack: Cloudflare Workers / Durable Objects / MCP Code Mode

- **Official Cloudflare Code Mode MCP:** attach `--profile cloudflare` (uses `https://mcp.cloudflare.com/mcp`, exposing compact `search` + `execute` Code Mode tools instead of 2,500+ raw API schemas — saves ~99% tokens).
- **Docs & skills:** `context7` + `cloudflare-platform-skills` / `cloudflare-computer` (installed per-project when needed).
- **Verification:** `wrangler types`, local Miniflare/Vitest tests, and Codex review before production deploy.
