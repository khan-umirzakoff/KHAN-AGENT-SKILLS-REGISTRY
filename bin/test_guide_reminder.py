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
new = {"file_path": "/no/such/mesh.py", "content": "x = 1\n" * 400}
shell = {"command": "cd /p && cat > src/new/mesh.mjs <<'E'\n" + "let x = 1;\n" * 300 + "E\nnode src/new/mesh.mjs"}
call = '{"type":"tool_use","name":"Read","input":{}}\n'
search = '{"type":"tool_use","name":"mcp__exa__web_search_exa","input":{}}\n'
stopped = ask("Write", new, call)
assert stopped["permissionDecision"] == "deny" and "search-reminder" in stopped["permissionDecisionReason"]
assert ask("Bash", shell, call)["permissionDecision"] == "deny"
assert ask("Write", new, call + json.dumps(stopped) + "\n") is None, "sent again, it goes through"
assert ask("Write", new, search + call * 20) is None, "looked up shortly before"
assert ask("Write", new, search + call * 60), "the look was long ago"
assert ask("Write", {**new, "content": "x = 1\n"}, call) is None, "a few lines"
assert ask("Write", {**new, "file_path": str(HOOK)}, call) is None, "not a new file"
assert ask("Write", {**new, "file_path": "/no/tests/test_mesh.py"}, call) is None
assert ask("Write", {**new, "file_path": "/w/fix-test/mesh.py"}, call, cwd="/w/fix-test"), "only the folders inside the project count"
assert ask("Write", {**new, "file_path": "/no/such/notes.md"}, call) is None
assert ask("Write", new, call, agent_id="a1") is None
assert ask("Agent", brief, transcript_path="/no/such/file") is None, "fails open"
print("ok")
