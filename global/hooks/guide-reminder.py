#!/usr/bin/env python3
"""PreToolUse hook (Claude Code): once per guide, sends a session to the guide it has not opened.
A brief is stopped before it goes out; a UI edit goes through with the reminder beside it.
Counted 2026-12-22 over four days: 17 of 23 sessions sent briefs without `briefs.md`, and 16 of the
17 chose no effort for the subagent; test runs that read it chose the model and the effort 4 of 4."""
import json
import re
import sys
from pathlib import Path

GUIDES = Path(__file__).resolve().parents[1] / "rules/guides"
LOOKUPS = {"Explore", "web-fetch", "claude-code-guide", "statusline-setup", "fork"}  # their brief is a question
UI = re.compile(r"\.(tsx|jsx|css|scss|vue|svelte)$")
SHELL_WRITE = re.compile(r"""(?:>\s*|\btee\s+(?:-a\s+)?|\bsed\s+[^\n;&|]*-i[^\n;&|]*\s)["']?"""
                         r"""([^\s"'<>|;&]+\.(?:tsx|jsx|css|scss|vue|svelte))\b""")
TEST = re.compile(r"\.(test|spec|stories)\.|(^|/)(tests?|__tests__|e2e|node_modules|dist)/")


def guide_for(tool, args):
    if tool in ("Agent", "mcp__ccd_session__start_session"):
        return "briefs.md" if args.get("prompt") and args.get("subagent_type") not in LOOKUPS else None
    path = args.get("file_path") or next(
        (p for p in SHELL_WRITE.findall(args.get("command") or "") if not TEST.search(p)), "")
    return "ui.md" if UI.search(path) and not TEST.search(path) else None


def known(transcript, guide):
    """The session opened the guide, or was reminded of it."""
    path, note = f"guides/{guide}".encode(), f"guide-reminder: {guide}".encode()
    with open(transcript, "rb") as lines:
        return any((path in line and b'"tool_use"' in line) or note in line for line in lines)


def main():
    payload = json.load(sys.stdin)
    guide = guide_for(payload.get("tool_name"), payload.get("tool_input") or {})
    # A subagent works from its brief.
    if not guide or payload.get("agent_id") or known(payload["transcript_path"], guide):
        return
    note = f"guide-reminder: {guide} is not open in this session. Read {GUIDES / guide}"
    if guide == "briefs.md":
        answer = {"permissionDecision": "deny",
                  "permissionDecisionReason": f"{note}, fit the brief, the model and the effort to it, then send it again."}
    else:
        answer = {"additionalContext": f"{note} before the next UI edit, and bring this one in line with it."}
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", **answer}}))


if __name__ == "__main__":
    try:
        main()
    except Exception:  # a broken reminder never stops work
        pass
