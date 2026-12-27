#!/usr/bin/env python3
"""Connect a project to our GlitchTip error tracking in one command, with no browser.

Usage:
  obs-connect ORG PROJECT --platform node [--set de:APP_UUID:SENTRY_DSN] [--set de:APP_UUID:VITE_SENTRY_DSN:build]
              [--no-telegram] [--alert-email] [--deploy] [--dry-run]

What it does, idempotently (a second run changes nothing):
1. Makes sure the GlitchTip organization ORG, its team (same slug) and PROJECT exist.
2. Reads the project's DSN.
3. Writes the DSN into each Coolify application named by --set (CONTEXT:APP_UUID:ENV_KEY[:build]),
   where CONTEXT is a Coolify profile: de, khan or uz. `:build` marks a build-time variable
   (Vite and other bundlers read the DSN when the image is built).
4. Sends new issues to the Telegram errors group: the relay's bot opens a topic "ORG · PROJECT" there
   and every alert lands in it (--no-telegram skips this). --alert-email adds an e-mail alert as well.
5. With --deploy: redeploys every application it changed so the new value takes effect.

The DSN and every token stay out of the output. Settings live outside this public repo:
- ~/.config/khan-agent-profiles/glitchtip.mcp.json: the GlitchTip URL (its MCP server's URL)
- ~/.config/khan-agent-profiles/glitchtip-admin.token: an API token with org/team/project write
- ~/.config/khan-agent-profiles/coolify*.mcp.json: the Coolify URLs (their MCP servers' URLs)
- ~/.local/share/coolify-mcp/credentials/{de,khan,uz}-token: the Coolify API tokens
- ~/.config/khan-agent-profiles/glitchtip-relay.{url,secret}: the Telegram relay (tools/glitchtip-telegram-relay)
Exit codes: 0 done, 2 bad input or missing settings, 1 an API refused a step.
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.request

PROFILES = os.path.expanduser("~/.config/khan-agent-profiles")
COOLIFY = {"de": ("coolify.mcp.json", "coolify_de_write"), "khan": ("coolify.mcp.json", "coolify_khan_write"),
           "uz": ("coolify-uz.mcp.json", "coolify_uz_write")}
# Some of our hosts sit behind a WAF that refuses Python's default user agent.
UA = "obs-connect/1"


class Refused(Exception):
    pass


def call(base, token, method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(base + path, data=data, method=method, headers={
        "Authorization": f"Bearer {token}", "Content-Type": "application/json", "Accept": "application/json",
        "User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=30) as res:
            raw = res.read()
            try:
                return json.loads(raw) if raw else None
            except ValueError:
                return raw.decode(errors="replace")
    except urllib.error.HTTPError as err:
        if err.code == 404:
            return None
        # The body may echo what we sent (a DSN), so only its first line of status goes out.
        raise Refused(f"{method} {path} -> HTTP {err.code}") from None


def settings_glitchtip():
    with open(os.path.join(PROFILES, "glitchtip.mcp.json")) as f:
        url = json.load(f)["mcpServers"]["glitchtip"]["url"]
    base = url.rsplit("/mcp", 1)[0]
    with open(os.path.join(PROFILES, "glitchtip-admin.token")) as f:
        return base, f.read().strip()


def settings_coolify(context):
    if context not in COOLIFY:
        raise SystemExit(f"unknown Coolify context {context!r}; use one of {', '.join(COOLIFY)}")
    name, server = COOLIFY[context]
    with open(os.path.join(PROFILES, name)) as f:
        url = json.load(f)["mcpServers"][server]["url"]
    with open(os.path.expanduser(f"~/.local/share/coolify-mcp/credentials/{context}-token")) as f:
        return url.rsplit("/mcp", 1)[0], f.read().strip()


def ensure_project(gt, token, org, project, platform, dry):
    steps = []
    if call(gt, token, "GET", f"/api/0/organizations/{org}/") is None:
        steps.append(f"create organization {org}")
        if not dry:
            call(gt, token, "POST", "/api/0/organizations/", {"name": org})
    teams = [] if dry and steps else call(gt, token, "GET", f"/api/0/organizations/{org}/teams/") or []
    if not any(t["slug"] == org for t in teams):
        steps.append(f"create team {org}")
        if not dry:
            call(gt, token, "POST", f"/api/0/organizations/{org}/teams/", {"slug": org})
    if call(gt, token, "GET", f"/api/0/projects/{org}/{project}/") is None:
        steps.append(f"create project {org}/{project} ({platform})")
        if not dry:
            call(gt, token, "POST", f"/api/0/teams/{org}/{org}/projects/", {"name": project, "platform": platform})
    return steps


def project_dsn(gt, token, org, project):
    keys = call(gt, token, "GET", f"/api/0/projects/{org}/{project}/keys/") or []
    if not keys:
        keys = [call(gt, token, "POST", f"/api/0/projects/{org}/{project}/keys/", {"name": "default"})]
    return keys[0]["dsn"]["public"]


def ensure_alert(gt, token, org, project, dry):
    alerts = call(gt, token, "GET", f"/api/0/projects/{org}/{project}/alerts/") or []
    if alerts:
        return []
    if not dry:
        call(gt, token, "POST", f"/api/0/projects/{org}/{project}/alerts/", {
            "name": "New issue", "timespanMinutes": 1, "quantity": 1,
            "alertRecipients": [{"recipientType": "email"}]})
    return ["add e-mail alert on new issues"]


def relay():
    with open(os.path.join(PROFILES, "glitchtip-relay.url")) as f:
        url = f.read().strip()
    with open(os.path.join(PROFILES, "glitchtip-relay.secret")) as f:
        return url, f.read().strip()


def ensure_telegram(gt, token, org, project, dry):
    url, secret = relay()
    hook = f"{url}/glitchtip/{org}/{project}?k={secret}"
    alerts = call(gt, token, "GET", f"/api/0/projects/{org}/{project}/alerts/") or []
    if any(r.get("url", "").startswith(f"{url}/glitchtip/") for a in alerts for r in a.get("alertRecipients") or []):
        return []
    if not dry:
        call(gt, token, "POST", f"/api/0/projects/{org}/{project}/alerts/", {
            "name": "Telegram", "timespanMinutes": 1, "quantity": 1,
            "alertRecipients": [{"recipientType": "webhook", "url": hook}]})
        # Opens the project's topic now, with a "connected" note, instead of at its first error.
        call(url, "", "POST", f"/topic/{org}/{project}?k={secret}", {})
    return [f"send new issues to the Telegram topic {org} · {project}"]


def set_env(context, app, key, value, build, dry):
    base, token = settings_coolify(context)
    current = call(base, token, "GET", f"/api/v1/applications/{app}/envs")
    if current is None:
        raise Refused(f"Coolify {context}: application {app} not found")
    same = [e for e in current if e["key"] == key and not e.get("is_preview")]
    if same and same[0].get("value") == value and bool(same[0].get("is_buildtime")) == build:
        return False
    if not dry:
        body = {"key": key, "value": value, "is_preview": False, "is_buildtime": build, "is_runtime": True}
        call(base, token, "PATCH" if same else "POST", f"/api/v1/applications/{app}/envs", body)
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("org")
    ap.add_argument("project")
    ap.add_argument("--platform", default="other", help="GlitchTip platform, e.g. node, javascript-react, python-django")
    ap.add_argument("--set", action="append", default=[], metavar="CONTEXT:APP:KEY[:build]")
    ap.add_argument("--no-telegram", action="store_true")
    ap.add_argument("--alert-email", action="store_true")
    ap.add_argument("--deploy", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    targets = []
    for spec in args.set:
        parts = spec.split(":")
        if len(parts) not in (3, 4) or (len(parts) == 4 and parts[3] != "build"):
            raise SystemExit(f"bad --set {spec!r}: use CONTEXT:APP_UUID:ENV_KEY[:build]")
        targets.append((parts[0], parts[1], parts[2], len(parts) == 4))
    try:
        gt, token = settings_glitchtip()
        steps = ensure_project(gt, token, args.org, args.project, args.platform, args.dry_run)
        dsn = None if args.dry_run and steps else project_dsn(gt, token, args.org, args.project)
        if not args.no_telegram and not (args.dry_run and steps):
            steps += ensure_telegram(gt, token, args.org, args.project, args.dry_run)
        elif not args.no_telegram:
            steps.append(f"send new issues to the Telegram topic {args.org} · {args.project}")
        if args.alert_email and not (args.dry_run and steps):
            steps += ensure_alert(gt, token, args.org, args.project, args.dry_run)
        changed = []
        for context, app, key, build in targets:
            if dsn is None or set_env(context, app, key, dsn, build, args.dry_run):
                steps.append(f"set {key} on {context}:{app}{' (build time)' if build else ''}")
                changed.append((context, app))
        if args.deploy and not args.dry_run:
            for context, app in dict.fromkeys(changed):
                base, ctoken = settings_coolify(context)
                call(base, ctoken, "POST", f"/api/v1/deploy?uuid={app}")
                steps.append(f"redeploy {context}:{app}")
    except FileNotFoundError as err:
        print(f"missing settings file: {err.filename}", file=sys.stderr)
        return 2
    except Refused as err:
        print(f"refused: {err}", file=sys.stderr)
        return 1
    prefix = "would " if args.dry_run else ""
    print("\n".join(prefix + s for s in steps) or "already connected; nothing to change")
    return 0


if __name__ == "__main__":
    sys.exit(main())
