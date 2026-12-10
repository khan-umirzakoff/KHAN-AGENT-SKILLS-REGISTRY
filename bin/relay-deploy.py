#!/usr/bin/env python3
"""Put the GlitchTip -> Telegram relay on a Coolify server, or update it there, in one command.

Usage:
  relay-deploy CONTEXT [--project UUID --server UUID --domain https://errors-relay.example.com] [--dry-run]

CONTEXT is a Coolify profile (de, khan, uz). On a server that already runs the relay it only updates the
code; --project, --server and --domain are needed where the relay does not exist yet (a server move).
Idempotent: a second run changes nothing.
1. Saves the topic list of the relay we use now (glitchtip-relay.topics.json), so projects keep their topics.
2. Saves the bot token and the chat id from the running relay if this machine does not hold them yet.
3. Creates or updates the Coolify application from tools/glitchtip-telegram-relay/relay.py, with its
   /data volume and its three variables, and deploys it when something changed.
4. Waits for the new relay, gives it the saved topic list, records its URL.
5. Points every GlitchTip Telegram alert that still names another relay at this one.

Settings, all in ~/.config/khan-agent-profiles (never in this public repo, never printed):
glitchtip-relay.{url,secret,bot-token,chat-id,topics.json}, plus what obs-connect reads.
Exit codes: 0 done, 2 bad input or missing settings, 1 an API refused a step.
"""
import argparse
import base64
import importlib.util
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

# Installed as a symlink in ~/.local/bin: resolve it to find the repo.
HERE = os.path.dirname(os.path.realpath(__file__))
_spec = importlib.util.spec_from_file_location("obs_connect", os.path.join(HERE, "obs-connect.py"))
obs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(obs)

NAME = "GlitchTip Telegram Relay"
SOURCE = os.path.join(HERE, "..", "tools", "glitchtip-telegram-relay", "relay.py")
ENV_FILES = {"TELEGRAM_BOT_TOKEN": "glitchtip-relay.bot-token", "TELEGRAM_CHAT_ID": "glitchtip-relay.chat-id",
             "RELAY_SECRET": "glitchtip-relay.secret"}
SHAPES = {"TELEGRAM_BOT_TOKEN": r"\d+:[\w-]{30,}", "TELEGRAM_CHAT_ID": r"-?\d+", "RELAY_SECRET": r"[\w-]{20,}"}


def dockerfile():
    with open(SOURCE) as f:
        code = f.read()
    return ("# syntax=docker/dockerfile:1\nFROM python:3.13-alpine\nCOPY <<'RELAY_EOF' /app/relay.py\n" + code
            + "RELAY_EOF\nENV PYTHONUNBUFFERED=1 DATA_DIR=/data\nEXPOSE 8080\n"
            "HEALTHCHECK CMD wget -qO- http://127.0.0.1:8080/health || exit 1\nCMD [\"python\", \"/app/relay.py\"]\n")


def path(name):
    return os.path.join(obs.PROFILES, name)


def read(name):
    try:
        with open(path(name)) as f:
            return f.read().strip()
    except FileNotFoundError:
        return ""


def save(name, text):
    fd = os.open(path(name), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        f.write(text + "\n")


def relay_call(url, secret, method, body=None):
    """GET or POST {url}/topics. None when the relay is unreachable or too old to know the route."""
    req = urllib.request.Request(f"{url}/topics?k={secret}", method=method, headers={"User-Agent": obs.UA},
                                 data=json.dumps(body).encode() if body is not None else None)
    try:
        with urllib.request.urlopen(req, timeout=15) as res:
            raw = res.read()
            return json.loads(raw) if method == "GET" else True
    except (urllib.error.URLError, ValueError, OSError):
        return None


def set_dockerfile(base, token, app, text):
    """Coolify versions differ on whether an update takes the Dockerfile as base64: send, read back, verify."""
    for body in (base64.b64encode(text.encode()).decode(), text):
        try:
            obs.call(base, token, "PATCH", f"/api/v1/applications/{app}", {"dockerfile": body})
        except obs.Refused:
            continue
        if (obs.call(base, token, "GET", f"/api/v1/applications/{app}") or {}).get("dockerfile") == text:
            return
    raise obs.Refused("Coolify did not store the relay's Dockerfile as sent; the application was not deployed")


def repoint_alerts(url, secret, dry):
    gt, token = obs.settings_glitchtip()
    steps = []
    for org in obs.call(gt, token, "GET", "/api/0/organizations/") or []:
        for project in obs.call(gt, token, "GET", f"/api/0/organizations/{org['slug']}/projects/") or []:
            where = f"/api/0/projects/{org['slug']}/{project['slug']}/alerts/"
            want = f"{url}/glitchtip/{org['slug']}/{project['slug']}?k={secret}"
            for alert in obs.call(gt, token, "GET", where) or []:
                hooks = [r for r in alert.get("alertRecipients") or []
                         if r.get("recipientType") == "webhook" and "/glitchtip/" in r.get("url", "")]
                if not hooks or all(r["url"] == want for r in hooks):
                    continue
                steps.append(f"point the Telegram alert of {org['slug']}/{project['slug']} at this relay")
                if not dry:
                    for r in hooks:
                        r["url"] = want
                    obs.call(gt, token, "PUT", f"{where}{alert['id']}/", {
                        "name": alert.get("name") or "Telegram", "timespanMinutes": alert["timespanMinutes"],
                        "quantity": alert["quantity"], "alertRecipients": alert["alertRecipients"]})
    return steps


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("context")
    ap.add_argument("--project")
    ap.add_argument("--server")
    ap.add_argument("--domain")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    dry, steps = args.dry_run, []
    try:
        base, token = obs.settings_coolify(args.context)
        old_url, secret = read("glitchtip-relay.url"), read("glitchtip-relay.secret")
        if not secret:
            print("missing settings file: glitchtip-relay.secret", file=sys.stderr)
            return 2

        saved = relay_call(old_url, secret, "GET") if old_url else None
        if saved is not None and saved != json.loads(read("glitchtip-relay.topics.json") or "{}"):
            steps.append(f"save the topic list ({len(saved)} projects)")
            if not dry:
                save("glitchtip-relay.topics.json", json.dumps(saved, indent=1))

        apps = [a for a in obs.call(base, token, "GET", "/api/v1/applications") or [] if a.get("name") == NAME]
        app = apps[0]["uuid"] if apps else None
        if app:
            live = {e["key"]: e.get("value") or "" for e in obs.call(base, token, "GET", f"/api/v1/applications/{app}/envs")
                    or [] if not e.get("is_preview")}
            for key, name in ENV_FILES.items():
                if not read(name) and live.get(key):
                    # Coolify may answer with a masked value: never save one as the secret.
                    if not re.fullmatch(SHAPES[key], live[key]):
                        raise obs.Refused(f"Coolify did not return a usable {key}; write {name} by hand")
                    steps.append(f"save {name} from the running relay")
                    if not dry:
                        save(name, live[key])
        missing = [name for name in ENV_FILES.values() if not read(name)]
        if missing and not (dry and app):
            print("missing settings file: " + ", ".join(missing), file=sys.stderr)
            return 2

        text, changed = dockerfile(), False
        if not app:
            if not (args.project and args.server and args.domain):
                print(f"no relay on {args.context} yet: give --project, --server and --domain", file=sys.stderr)
                return 2
            steps += [f"create the application on {args.context}", "add its /data volume"]
            changed = True
            if not dry:
                made = obs.call(base, token, "POST", "/api/v1/applications/dockerfile", {
                    "project_uuid": args.project, "server_uuid": args.server, "environment_name": "production",
                    "name": NAME, "dockerfile": base64.b64encode(text.encode()).decode(), "ports_exposes": "8080",
                    "domains": args.domain, "instant_deploy": False})
                app = made["uuid"]
                set_dockerfile(base, token, app, text)
                obs.call(base, token, "POST", f"/api/v1/applications/{app}/storages",
                         {"type": "persistent", "name": "glitchtip-relay-data", "mount_path": "/data"})
        else:
            current = obs.call(base, token, "GET", f"/api/v1/applications/{app}")
            if current.get("dockerfile") != text:
                steps.append("update the relay's code")
                changed = True
                if not dry:
                    set_dockerfile(base, token, app, text)
            if args.domain and current.get("fqdn") != args.domain:
                steps.append(f"move the relay to {args.domain}")
                changed = True
                if not dry:
                    obs.call(base, token, "PATCH", f"/api/v1/applications/{app}", {"domains": args.domain})
        for key, name in ENV_FILES.items():
            if app and read(name) and obs.set_env(args.context, app, key, read(name), False, dry):
                steps.append(f"set {key}")
                changed = True

        url = (args.domain or (obs.call(base, token, "GET", f"/api/v1/applications/{app}") or {}).get("fqdn")
               or old_url) if app else args.domain
        url = url.split(",")[0].rstrip("/")
        if changed:
            steps.append("deploy the relay")
        if changed and not dry:
            obs.call(base, token, "POST", f"/api/v1/deploy?uuid={app}")
            deadline = time.time() + 600
            # /topics exists only in the new code, so it also tells the old container from the new one.
            while relay_call(url, secret, "GET") is None:
                if time.time() > deadline:
                    raise obs.Refused(f"the relay at {url} did not come up within 10 minutes; check its deployment")
                time.sleep(10)

        topics = json.loads(read("glitchtip-relay.topics.json") or "{}")
        now = None if dry and changed else relay_call(url, secret, "GET")
        if topics and (now is None or any(k not in now for k in topics)):
            steps.append(f"give the relay the saved topic list ({len(topics)} projects)")
            if not dry and relay_call(url, secret, "POST", topics) is None:
                raise obs.Refused("the relay refused the saved topic list")
        if url != old_url:
            steps.append("record the relay's new URL")
            if not dry:
                save("glitchtip-relay.url", url)
        steps += repoint_alerts(url, secret, dry)
    except FileNotFoundError as err:
        print(f"missing settings file: {err.filename}", file=sys.stderr)
        return 2
    except obs.Refused as err:
        print(f"refused: {err}", file=sys.stderr)
        return 1
    print("\n".join(("would " if dry else "") + s for s in steps) or "relay is up to date; nothing to change")
    return 0


if __name__ == "__main__":
    sys.exit(main())
