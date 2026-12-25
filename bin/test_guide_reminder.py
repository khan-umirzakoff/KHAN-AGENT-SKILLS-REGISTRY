"""python3 bin/test_guide_reminder.py"""
import json
import subprocess
import tempfile
from pathlib import Path

HOOK = Path(__file__).resolve().parents[1] / "global/hooks/guide-reminder.py"


def ask(tool, args, transcript="", **more):
    with tempfile.NamedTemporaryFile("w", suffix=".jsonl") as log:
        log.write(transcript)
        log.flush()
        payload = {"tool_name": tool, "tool_input": args, "transcript_path": log.name, **more}
        done = subprocess.run([HOOK], input=json.dumps(payload), capture_output=True, text=True, check=True)
    return json.loads(done.stdout)["hookSpecificOutput"] if done.stdout else None


brief = {"prompt": "Fix it", "subagent_type": "general-purpose"}
read = '{"type":"tool_use","name":"Read","input":{"file_path":"/x/global/rules/guides/briefs.md"}}\n'
first = ask("Agent", brief)
assert first["permissionDecision"] == "deny" and "guides/briefs.md" in first["permissionDecisionReason"]
assert ask("Agent", brief, read) is None
assert ask("mcp__ccd_session__start_session", {"prompt": "Fix it"}, read) is None
assert ask("Agent", brief, '{"text":"rules name guides/briefs.md"}\n'), "naming the guide is not opening it"
assert ask("Agent", brief, json.dumps(first) + "\n") is None, "reminded once"
assert ask("Agent", {**brief, "subagent_type": "Explore"}) is None
assert ask("Agent", brief, agent_id="a1") is None
assert ask("mcp__ccd_session__start_session", {"title": "offer card"}) is None
edit = ask("Edit", {"file_path": "/p/src/card.tsx"}, read)
assert "permissionDecision" not in edit and "guides/ui.md" in edit["additionalContext"]
assert "guides/ui.md" in ask("Bash", {"command": "cd /p && cat > src/card.tsx <<'E'\nx\nE"})["additionalContext"]
assert "guides/ui.md" in ask("Bash", {"command": "sed -i '' 's/a/b/' src/app.css"})["additionalContext"]
assert ask("Bash", {"command": "cat src/card.tsx > /tmp/copy.txt; pnpm test src/card.test.tsx"}) is None
assert ask("Edit", {"file_path": "/p/src/card.test.tsx"}) is None
assert ask("Edit", {"file_path": "/p/api/views.py"}) is None
assert ask("Agent", brief, transcript_path="/no/such/file") is None, "fails open"
print("ok")
