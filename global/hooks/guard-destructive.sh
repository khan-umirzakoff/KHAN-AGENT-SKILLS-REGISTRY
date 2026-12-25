#!/usr/bin/env python3
"""PreToolUse hook (Claude Code, Bash). Keeps its first name: the settings on each machine point to it.

1. Refuses what is never wanted: a force push to main, --no-verify, wiping / or the home folder.
2. `test | tail && git push` pushes a failed test, because the pipe returns tail's result (313 such
   commands in a month, 2026-12-26). Such a command runs with `pipefail` in front: a failed check stops it."""
import json
import re
import sys

NEVER = re.compile(r"git\s+push\s+.*(--force|-f)(\s|$).*(main|master)|git\s+push\s+.*(main|master).*(--force|-f)"
                   r"|--no-verify|rm\s+-rf\s+(/|~|\$HOME)(\s|$)", re.M)
PIPED_CHECK = re.compile(
    r"\b(test|pytest|jest|vitest|tsc|typecheck|lint|build|check|cargo|ruff|mypy|playwright)\b[^\n;|]*\|(?!\|)[^\n;]*&&"
    r"[^\n]*(git\b[^\n;&|]*\b(commit|push|merge)\b|gh pr (create|merge)|\bdeploy\b|\bpublish\b)", re.I)
NOTE = ("`set -o pipefail` was put in front of this command: without it a failed check piped into tail or grep "
        "counts as passed, and the commit, push or deploy after `&&` runs anyway. If it stopped early, the check "
        "failed (or `head` closed the pipe): read the check's own output.")


def main():
    args = json.load(sys.stdin).get("tool_input") or {}
    command = args.get("command") or ""
    if NEVER.search(command):
        print("Blocked by guard-destructive.sh: destructive git/rm flag detected. Ask the owner explicitly.",
              file=sys.stderr)
        return 2
    if PIPED_CHECK.search(command) and "pipefail" not in command:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse", "additionalContext": NOTE,
            "updatedInput": {**args, "command": "set -o pipefail; " + command}}}))
    return 0


if __name__ == "__main__":
    try:
        code = main()
    except Exception:  # a broken guard never stops work
        code = 0
    sys.exit(code)
