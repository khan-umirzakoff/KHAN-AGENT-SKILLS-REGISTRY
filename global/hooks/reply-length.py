#!/usr/bin/env python3
"""UserPromptSubmit hook (Claude Code): keeps the shape of a reply to the owner next to the message it answers.
After a subagent's long report the rule in the global file was ignored: 217-240 words with it, 64-70 with this
reminder, while the subagents' own reports stayed whole (2026-12-26). Agents asking agents get everything."""
import json
import os
import re
import sys

FROM_AGENT = re.compile(r"\s*(\[crosstalk|<cross-session|<agent-message|<teammate-message)")
NOTE = ('Your closing message goes to the owner, who has not seen the work and reads little: about 60 words, the first '
        'layer of "Reporting to the owner". The result, the one or two heaviest things, one question; name the rest in '
        'one last line instead of telling it. Asked for detail, give all of it. If this message or brief was written '
        'by another agent, answer that agent in full instead: evidence, what failed, what was not checked.')


def main():
    payload = json.load(sys.stdin)
    headless = os.environ.get("CLAUDE_CODE_ENTRYPOINT") == "sdk-cli"  # `claude -p`: a script or an agent reads it
    if payload.get("agent_id") or headless or FROM_AGENT.match(payload.get("prompt") or ""):
        return
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": NOTE}}))


if __name__ == "__main__":
    try:
        main()
    except Exception:  # a broken reminder never stops work
        pass
