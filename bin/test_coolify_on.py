"""Self-check for coolify-on.py against a fake `coolify`. Run: python3 bin/test_coolify_on.py"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
FAKE = r'''#!/usr/bin/env python3
import json, os, sys
args = sys.argv[1:]
log = os.environ["HOME"] + "/calls"
open(log, "a").write(json.dumps(args) + "\n")
seen = sum(json.loads(l) == args for l in open(log))
a, mode = " ".join(args[4:]), os.environ.get("MODE", "")
if "task create" in a: print(json.dumps({"uuid": "T1"}))
elif "task execute " in a: print("queued") if mode != "refused" else sys.exit("no permission")
elif "task executions" in a:
    print("[]" if seen == 1 else json.dumps([{"status": "failed" if mode == "fails" else "success", "message": "OUT"}]))
elif "task delete" in a: print("Scheduled task deleted.")
elif "deploy uuid" in a: print(json.dumps({"deployments": [{"deployment_uuid": "D1"}]}))
elif "deploy get" in a:
    if seen == 2: sys.exit("HTTP 502")
    print(json.dumps({"status": "in_progress" if seen < 3 else "failed" if mode == "fails" else "finished"}))
else: print("PASSED " + " ".join(args))
'''


def on(*args, mode=""):
    with tempfile.TemporaryDirectory() as home:
        h = Path(home)
        profiles, keys, fake = h / ".config/khan-agent-profiles", h / ".local/share/coolify-mcp/credentials", h / "coolify"
        profiles.mkdir(parents=True), keys.mkdir(parents=True)
        server = lambda n: {f"coolify_{n}_write": {"type": "http", "url": f"https://{n}.test/mcp"}}
        (profiles / "coolify.mcp.json").write_text(json.dumps({"mcpServers": {**server("de"), **server("khan")}}))
        (profiles / "coolify-uz.mcp.json").write_text(json.dumps({"mcpServers": server("uz")}))
        for n in ("de", "khan", "uz"):
            (keys / f"{n}-token").write_text(f"key-{n}\n")
        fake.write_text(FAKE), fake.chmod(0o755)
        r = subprocess.run([sys.executable, HERE / "coolify-on.py", *args], capture_output=True, text=True,
                           env={**os.environ, "HOME": home, "MODE": mode, "PATH": f"{home}:{os.environ['PATH']}"})
        config = h / ".config/coolify/config.json"
        calls = [json.loads(x) for x in (h / "calls").read_text().splitlines()] if (h / "calls").exists() else []
        saved = json.loads(config.read_text())["instances"] if config.exists() else []
        assert not config.exists() or config.stat().st_mode & 0o777 == 0o600
        return r, [" ".join(c) for c in calls], saved


r, calls, saved = on("de", "run", "A1", "echo hi")
assert (r.returncode, r.stdout) == (0, "OUT\n"), r
assert all(c.startswith("--context de ") for c in calls) and "--enabled=false" in calls[0], calls
assert sum("task execute " in c for c in calls) == 1 and "task delete A1 T1" in calls[-1], calls
assert {"name": "uz", "fqdn": "https://uz.test", "token": "key-uz"} in saved, saved
r, calls, _ = on("uz", "run", "S1", "--service", "--container", "db", "false", mode="fails")
assert r.returncode == 1 and "OUT" in r.stdout and " service task create S1 " in calls[0] and "task delete" in calls[-1], (r, calls)
r, calls, _ = on("de", "run", "A1", "echo hi", mode="refused")
assert r.returncode == 1 and "no permission" in r.stderr and "task delete" in calls[-1], (r, calls)
r, calls, _ = on("de", "run", "A1", "x" * 256)
assert r.returncode == 1 and not calls, (r, calls)
assert on("de", "deploy-wait", "A1")[0].returncode == 0  # one lost answer on the way does not end the wait
r, calls, _ = on("de", "deploy-wait", "A1", mode="fails")
assert r.returncode == 1 and "deployments logs A1 D1" in calls[-1], (r, calls)
assert on("khan", "app", "list")[0].stdout == "PASSED --context khan app list\n"
for bad in (("prod", "app", "list"), ("de", "context", "use", "uz"), ("de", "app", "list", "--context=uz"), ("de",)):
    r, calls, _ = on(*bad)
    assert r.returncode == 2 and not calls, (bad, r, calls)
print("ok")
