#!/usr/bin/env bash
# Deterministic PreToolUse guard against destructive shell footguns.
# Reads Claude Code hook JSON on stdin; blocks exit code 2 on dangerous commands.
set -euo pipefail

payload="$(cat)"
cmd="$(python3 -c '
import json, sys
try:
    d = json.loads(sys.stdin.read())
    ti = d.get("tool_input") or {}
    print(ti.get("command") or "")
except Exception:
    print("")
' <<< "$payload")"

if [[ -z "$cmd" ]]; then
  exit 0
fi

# Block force-push to main/master, --no-verify, or destructive root/home wipes
if echo "$cmd" | grep -Eq 'git[[:space:]]+push[[:space:]]+.*(--force|-f)([[:space:]]|$).*(main|master)|git[[:space:]]+push[[:space:]]+.*(main|master).*(--force|-f)|--no-verify|rm[[:space:]]+-rf[[:space:]]+(/|~|\$HOME)([[:space:]]|$)'; then
  echo "Blocked by guard-destructive.sh: destructive git/rm flag detected. Ask the owner explicitly." >&2
  exit 2
fi

exit 0
