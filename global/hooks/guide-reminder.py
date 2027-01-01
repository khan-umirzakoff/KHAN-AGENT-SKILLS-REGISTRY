#!/usr/bin/env python3
"""PreToolUse hook (Claude Code). Once per guide, sends a session to the guide it has not opened; stops a new source
file once when nothing was looked up in the last 50 calls.
A brief is stopped before it goes out; a UI edit goes through with the reminder beside it.
Counted 2026-12-22 over four days: 17 of 23 sessions sent briefs without `briefs.md`, and 16 of the
17 chose no effort for the subagent; test runs that read it chose the model and the effort 4 of 4.
Counted 2027-01-01 over a month: a search came shortly before 64% of sessions' first new files, 47% from the sixth on.
Fresh runs follow the written rule; a long session replayed to the same point skipped it 2 of 2, and with this note
looked first 3 of 3 (a note that let "our own logic" pass was answered without a look)."""
import json
import os
import re
import sys
from collections import deque
from pathlib import Path

GUIDES = Path(__file__).resolve().parents[1] / "rules/guides"
LOOKUPS = {"Explore", "web-fetch", "claude-code-guide", "statusline-setup", "fork"}  # their brief is a question
UI = re.compile(r"\.(tsx|jsx|css|scss|vue|svelte)$")
SHELL_WRITE = re.compile(r"""(?:>\s*|\btee\s+(?:-a\s+)?|\bsed\s+[^\n;&|]*-i[^\n;&|]*\s)["']?"""
                         r"""([^\s"'<>|;&]+\.(?:tsx|jsx|css|scss|vue|svelte))\b""")
TEST = re.compile(r"\.(test|spec|stories)\.|(^|/)(tests?|__tests__|e2e|node_modules|dist)/")

CODE = r"\.(?:py|rs|go|js|mjs|cjs|ts|tsx|jsx|vue|svelte|gd|gdshader|cs|kt|swift|dart|c|cc|cpp|sh)"
HEREDOC = re.compile(rf""">\s*["']?([^\s"'<>|;&]+{CODE})["']?\s*<<-?\s*["']?(\w+)["']?[^\n]*\n(.*?)\n\s*\2\b""", re.S)
SIDE = re.compile(r"(^|[/_.-])(tests?|__tests__|spec|e2e|stories|migrations|generated|scratchpad)([/_.-]|$)")
LOOKUP = re.compile(rb'"name": ?"(?:[^"]*(?:exa|context7|serper|crates|ghidra|rea__)[^"]*|WebFetch|WebSearch|Agent)"'
                    rb"|(?:npm|pnpm) (?:view|search|info)|gh (?:search|api)|deps\.dev|crates\.io|registry\.npmjs"
                    rb"|pypi\.org|modern-web-guidance|(?:UI|BACKEND)-CATALOG|guides/libraries\.md")
SEARCH = "search-reminder: nothing was looked up before this new file"


def unsearched(payload):
    """A new source file of 2000+ characters with no lookup, and no such note, in the last 50 calls."""
    args, cwd = payload.get("tool_input") or {}, Path(payload.get("cwd") or ".")
    files = ([(args.get("file_path") or "", args.get("content") or "")] if payload.get("tool_name") == "Write"
             else [(path, text) for path, _, text in HEREDOC.findall(args.get("command") or "")])
    if not any(len(text) >= 2000 and re.search(CODE + "$", path) and not SIDE.search(os.path.relpath(cwd / path, cwd))
               and not (cwd / path).exists() for path, text in files):
        return False
    with open(payload["transcript_path"], "rb") as lines:
        calls = deque((x for x in lines if b'"tool_use"' in x or SEARCH.encode() in x), 50)
    return not any(LOOKUP.search(x) or SEARCH.encode() in x for x in calls)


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
    if not payload.get("agent_id") and unsearched(payload):
        answer = {"permissionDecision": "deny", "permissionDecisionReason": (
            f"{SEARCH}. Even a file of our own logic holds parts others have solved: reading or writing a format, a "
            "bridge between languages or processes, a protocol, an algorithm, a shader, a rig. Name those parts, look "
            f"each one up now ({GUIDES / 'libraries.md'} says where), say in a line what you found, then send the file "
            "again, changed or not. 'This is our own logic' without a look is a guess. No search tool works: say so, and send it again.")}
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", **answer}}))
        return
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
