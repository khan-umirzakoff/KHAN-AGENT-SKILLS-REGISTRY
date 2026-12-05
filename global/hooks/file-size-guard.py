#!/usr/bin/env python3
"""PostToolUse hook (Claude Code Write|Edit, Codex apply_patch): tells the agent when an edit
pushes a source file past 600 lines (aim) or 1000 lines (cap). Silent for files that were
already over the line in git HEAD and did not grow, so legacy files do not nag on every edit."""
import json
import re
import subprocess
import sys
from pathlib import Path

AIM, CAP = 600, 1000
CODE = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".py", ".go", ".rs", ".swift", ".kt", ".java",
        ".rb", ".php", ".cs", ".dart", ".vue", ".svelte", ".gd", ".css", ".scss", ".sh"}
SKIP = re.compile(r"(^|/)(node_modules|vendor|dist|build|migrations|generated|__generated__|\.next|\.venv)/"
                  r"|\.(min|gen|generated)\.|\.d\.ts$|_pb2\.py$|\.lock$")


def edited_paths(payload):
    tool_input = payload.get("tool_input") or {}
    if tool_input.get("file_path"):
        return [tool_input["file_path"]]
    # Codex sends the raw patch: "*** Add File: p", "*** Update File: p", "*** Move to: p"
    patch = tool_input.get("command") or ""
    return re.findall(r"^\*\*\* (?:Add File|Update File|Move to): (.+)$", patch, re.M)


def head_lines(path):
    try:
        top = subprocess.run(["git", "-C", str(path.parent), "rev-parse", "--show-toplevel"],
                             capture_output=True, text=True, timeout=5).stdout.strip()
        if not top:
            return 0
        rel = path.resolve().relative_to(Path(top).resolve())
        out = subprocess.run(["git", "-C", top, "show", f"HEAD:{rel.as_posix()}"],
                             capture_output=True, timeout=5)
        return out.stdout.count(b"\n") if out.returncode == 0 else 0
    except Exception:
        return 0


def main():
    try:
        payload = json.load(sys.stdin)
    except Exception:
        return
    cwd = Path(payload.get("cwd") or ".")
    notes = []
    for raw in edited_paths(payload):
        path = Path(raw) if Path(raw).is_absolute() else cwd / raw
        if path.suffix not in CODE or SKIP.search(path.as_posix()) or not path.is_file():
            continue
        now = path.read_bytes().count(b"\n")
        if now <= AIM:
            continue
        before = head_lines(path)
        if now > CAP and before <= CAP:
            notes.append(f"{path.name} is now {now} lines, over the {CAP}-line cap for source files. "
                         "It needs splitting along a real seam (a feature, a layer, a component) before this task is done.")
        elif now > CAP and now > before:
            notes.append(f"{path.name} was already over the {CAP}-line cap and grew from {before} to {now} lines. "
                         "New code belongs in a separate module.")
        elif now <= CAP and before <= AIM:
            notes.append(f"{path.name} is now {now} lines, past the {AIM}-line aim. "
                         f"A split is due before it reaches the {CAP}-line cap.")
    if notes:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse",
                                                 "additionalContext": " ".join(notes)}}))


main()
