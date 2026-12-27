#!/usr/bin/env python3
"""The official Coolify CLI on one of our servers, for what Coolify's own MCP does badly.

Usage:
  coolify-on SERVER run UUID [--service] [--container NAME] [--timeout SECONDS] 'COMMAND'
  coolify-on SERVER deploy-wait UUID [--force] [--timeout SECONDS]
  coolify-on SERVER ANY CLI COMMAND ...

SERVER is de, khan or uz, named every time: the CLI's own "current context" is shared between sessions,
so a command could land on the wrong server.

run          runs COMMAND once inside the app's (or, with --service, the service's) container and prints its output.
             A Compose app or a service with several containers needs --container.
deploy-wait  deploys and waits for the end; a failed deployment prints the end of its log.
Others       go to the CLI as they are: `app env get UUID KEY -s` shows one value (the MCP can only return all of
             them), `app env sync UUID --file .env` sends values without printing them, `app deployments logs UUID`.

Exit codes: 0 done, 1 the command, deployment or API call failed, 2 bad input or missing settings, 3 still running.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from importlib import import_module
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
obs = import_module("obs-connect")
POLL_S = 3


def write_config():
    """The CLI reads tokens only from its own file, so that file follows our key files (0600)."""
    path = Path.home() / ".config/coolify/config.json"
    instances = [{"name": n, "fqdn": b, "token": t} for n in obs.COOLIFY for b, t in [obs.settings_coolify(n)]]
    try:
        config = json.loads(path.read_text())
    except (OSError, ValueError):
        config = {}
    if config.get("instances") == instances:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent)  # mkstemp is 0600; the rename keeps parallel sessions safe
    with os.fdopen(fd, "w") as f:
        json.dump({**config, "instances": instances}, f)
    os.replace(tmp, path)


def cli(server, *args):
    r = subprocess.run(["coolify", "--context", server, "--format", "json", *args], capture_output=True, text=True)
    if r.returncode:
        raise obs.Refused((r.stderr or r.stdout).strip())
    try:
        return json.loads(r.stdout)
    except ValueError:  # `task execute` and `task delete` answer in plain words
        return None


def poll(read, done, seconds):
    """read() until done(result), or None when the time is up; Coolify may miss a few answers while it is busy."""
    end, missed = time.monotonic() + seconds, 0
    while time.monotonic() < end:
        try:
            result, missed = read(), 0
            if done(result):
                return result
        except obs.Refused:
            missed += 1
            if missed == 5:
                raise
        time.sleep(POLL_S)
    return None


def run(server, a):
    if len(a.command) > 255:  # Coolify stores it in a varchar(255) and answers a longer one with a bare HTTP 500
        raise obs.Refused(f"the command has {len(a.command)} characters, Coolify takes 255: split it")
    kind = "service" if a.service else "app"
    # Disabled, so the scheduler never starts it: it runs only when executed here, once.
    task = cli(server, kind, "task", "create", a.uuid, "--name", "coolify-on run", "--command", a.command,
               "--frequency", "0 0 1 1 *", "--enabled=false", "--timeout", str(a.timeout),
               *(["--container", a.container] if a.container else []))["uuid"]
    delete = ["task", "delete", a.uuid, task]
    try:
        cli(server, kind, "task", "execute", a.uuid, task)
        runs = poll(lambda: cli(server, kind, "task", "executions", a.uuid, task),
                    lambda r: r and r[0]["status"] != "running", a.timeout + 30)
    except obs.Refused:
        cli(server, kind, *delete)
        raise
    if runs is None:  # deleting the task now would lose the result
        print(f"still running; read it with: coolify-on {server} {kind} task executions {a.uuid} {task}\n"
              f"then remove it with: coolify-on {server} {kind} {' '.join(delete)}", file=sys.stderr)
        return 3
    cli(server, kind, *delete)
    print(runs[0].get("message") or "")
    if runs[0]["status"] != "success":
        print(f"coolify-on: the command ended as {runs[0]['status']}", file=sys.stderr)
        return 1
    return 0


def deploy_wait(server, a):
    made = cli(server, "deploy", "uuid", a.uuid, *(["--force"] if a.force else []))
    first = (made.get("deployments") or [made])[0]
    deployment = first.get("deployment_uuid")
    if not deployment:
        print(first.get("message") or "started; a service has no deployment to wait for")
        return 0
    end = poll(lambda: cli(server, "deploy", "get", deployment),
               lambda d: d["status"] not in ("queued", "in_progress"), a.timeout)
    if end is None:
        print(f"still running: deployment {deployment}", file=sys.stderr)
        return 3
    print(f"{end['status']}: {end.get('application_name')} {(end.get('commit') or '')[:9]} deployment {deployment}")
    if end["status"] == "finished":
        return 0
    subprocess.run(["coolify", "--context", server, "app", "deployments", "logs", a.uuid, deployment, "-n", "40"])
    return 1


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in obs.COOLIFY:
        print(__doc__, file=sys.stderr)
        return 2
    server, rest = sys.argv[1], sys.argv[2:]
    if not shutil.which("coolify"):
        print("coolify-on: the Coolify CLI is missing; run bin/setup-machine.py --apply", file=sys.stderr)
        return 2
    if any(x == "--context" or x.startswith("--context=") for x in rest) or rest[0] == "context":
        print("coolify-on: the server is the first word; contexts are written from our key files", file=sys.stderr)
        return 2
    write_config()
    if rest[0] not in ("run", "deploy-wait"):
        os.execvp("coolify", ["coolify", "--context", server, *rest])
    p = argparse.ArgumentParser(prog=f"coolify-on {server} {rest[0]}")
    p.add_argument("uuid")
    if rest[0] == "run":
        p.add_argument("command")
        p.add_argument("--service", action="store_true")
        p.add_argument("--container")
        p.add_argument("--timeout", type=int, default=300)
    else:
        p.add_argument("--force", action="store_true")
        p.add_argument("--timeout", type=int, default=900)
    try:
        return (run if rest[0] == "run" else deploy_wait)(server, p.parse_args(rest[1:]))
    except obs.Refused as e:
        print(f"coolify-on: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
