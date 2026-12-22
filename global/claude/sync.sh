#!/usr/bin/env bash
# Timer bridge: launchd on the Mac (~/Library/LaunchAgents/com.khan.global-claude-sync.plist),
# systemd on Ubuntu (global/linux/agent-registry-sync.timer). Pulls the latest rules, then renders them.
# Keeps local agent rules in sync cleanly without leaking secrets or failing when offline.
set -euo pipefail

REAL_SCRIPT="$(python3 -c 'import os,sys; print(os.path.realpath(sys.argv[1]))' "${BASH_SOURCE[0]}")"
SCRIPT_DIR="$(cd "$(dirname "$REAL_SCRIPT")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
# launchd and systemd start this with a bare PATH; the agents' CLIs and uv live here.
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"

# global/claude/CLAUDE.md is rendered by bin/sync.sh below; drop the local render so it cannot block the pull.
git -C "$ROOT_DIR" checkout -- global/claude/CLAUDE.md 2>/dev/null || true
# Offline, a local edit or an unpushed commit must not stop the render: skip the pull and say so.
GIT_TERMINAL_PROMPT=0 GIT_HTTP_LOW_SPEED_LIMIT=1000 GIT_HTTP_LOW_SPEED_TIME=20 \
  git -C "$ROOT_DIR" pull --ff-only --quiet || echo "git pull skipped ($(date '+%Y-%m-%d %H:%M:%S'))"
# Our private test results, the same on both laptops: a commit whose push failed goes out here too.
if [[ -d "$HOME/PROJECTS/agent-benchmarks/.git" ]]; then
  { GIT_TERMINAL_PROMPT=0 git -C "$HOME/PROJECTS/agent-benchmarks" pull --ff-only --quiet \
    && GIT_TERMINAL_PROMPT=0 git -C "$HOME/PROJECTS/agent-benchmarks" push --quiet; } \
    || echo "agent-benchmarks not synced ($(date '+%Y-%m-%d %H:%M:%S'))"
fi
bash "$ROOT_DIR/bin/machine-care.sh" || true   # limits and cache prune must never stop the render
# The agents' keys, encrypted in their own private repository; a changed one reaches the MCP settings just below.
bash "$ROOT_DIR/bin/sync-keys.sh" || echo "keys not synced ($(date '+%Y-%m-%d %H:%M:%S'))"
# MCP servers' launch flags and keys back to the manifest in Claude, Codex and Antigravity; retired servers removed.
# Global skills the manifest lists and this machine lacks are installed.
python3 "$ROOT_DIR/bin/setup-machine.py" --mcp-args --apply || true
exec "$ROOT_DIR/bin/sync.sh"
