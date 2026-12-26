"""python3 bin/test_hooks.py: the shell guard and the file-size guard. HOOKS=<dir> tests another copy."""
import json
import os
import subprocess
import tempfile
from pathlib import Path

HOOKS = Path(os.environ.get("HOOKS") or Path(__file__).resolve().parents[1] / "global/hooks")


def run(hook, payload):
    return subprocess.run([HOOKS / hook], input=json.dumps(payload), capture_output=True, text=True)


def shell(command):
    done = run("guard-destructive.sh", {"tool_input": {"command": command, "timeout": 5}})
    new = json.loads(done.stdout)["hookSpecificOutput"]["updatedInput"] if done.stdout else None
    return done.returncode, new


# Never wanted: refused. The same words in a safe form pass.
for bad in ("git push --force origin main", "git push origin main -f", "git commit --no-verify -m x",
            "rm -rf ~", "cd /tmp && rm -rf / "):
    assert shell(bad)[0] == 2, bad
for good in ("git push origin main", "rm -rf ./dist", "git push --force-with-lease origin feat/x", "ls"):
    assert shell(good) == (0, None), good

# A piped check before a commit, push or deploy gets pipefail; everything else is left as written.
for risky in ("pnpm test | tail -3 && git push", "npx tsc --noEmit 2>&1 | head && git add a && git commit -m x",
              "cargo check 2>&1 | tail -1 && ./deploy.sh"):
    code, new = shell(risky)
    assert code == 0 and new == {"command": "set -o pipefail; " + risky, "timeout": 5}, risky
for fine in ("pnpm test && git push", "pnpm test | tail -3", "git log | head -3 && ls", "pnpm test || git commit",
             "set -o pipefail; pnpm test | tail -3 && git push"):
    assert shell(fine) == (0, None), fine

# The point of it: with a real failing check, the step after && does not run.
for sh in ("bash", "zsh"):
    fake = "test() { echo FAIL; return 1; }; test | tail -1 && echo git push"
    if subprocess.run(["which", sh], capture_output=True).returncode == 0:
        before = subprocess.run([sh, "-c", fake], capture_output=True, text=True).stdout
        after = subprocess.run([sh, "-c", shell(fake)[1]["command"]], capture_output=True, text=True).stdout
        assert "git push" in before and "git push" not in after, sh

# File size: an edit through the shell is seen like one through Write; a file only read is not.
with tempfile.TemporaryDirectory() as d:
    repo = Path(d)
    subprocess.run(["git", "init", "-q", d], check=True)
    (repo / "src").mkdir()
    big = repo / "src/big.py"
    big.write_text("x = 1\n" * 700)

    def size(args):
        return run("file-size-guard.py", {"cwd": d, "tool_input": args}).stdout

    assert "past the 600-line aim" in size({"file_path": str(big)})
    assert "past the 600-line aim" in size({"command": "cat > src/big.py <<'E'\nx\nE"})
    assert "past the 600-line aim" in size({"command": "cd src && sed -i '' 's/1/2/' big.py"})
    assert size({"command": "wc -l src/big.py"}) == ""
    os.utime(big, (1, 1))
    assert size({"command": "cat src/big.py > /tmp/copy.txt"}) == ""
assert run("guard-destructive.sh", {}).returncode == 0

# The reply reminder: for the owner's messages and finished background work, not for agents or `claude -p`.
def reminded(prompt, entry="claude-desktop", **more):
    return bool(subprocess.run([HOOKS / "reply-length.py"], input=json.dumps({"prompt": prompt, **more}), text=True,
                               capture_output=True, env={**os.environ, "CLAUDE_CODE_ENTRYPOINT": entry}).stdout)


assert reminded("nima bo'ldi?") and reminded("<task-notification>done") and reminded("fix it", entry="cli")
assert not reminded("[crosstalk from codex] check this") and not reminded("fix it", agent_id="a1")
assert not reminded("fix it", entry="sdk-cli")
print("ok")
