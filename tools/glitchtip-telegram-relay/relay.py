"""GlitchTip -> Telegram forum relay: every project gets its own topic, opened by the bot itself.

GlitchTip's generic webhook alert posts to  POST /glitchtip/<org>/<project>?k=<RELAY_SECRET>.
The relay opens a topic named "<org> · <project>" in TELEGRAM_CHAT_ID on first use, remembers it in
DATA_DIR/topics.json, and posts each issue there. POST /topic/<org>/<project>?k=... opens the topic up
front (obs-connect calls it when it connects a project). GET /health answers ok.
GET /topics?k=... returns the topic list and POST /topics?k=... merges one in (known projects keep their
topic): relay-deploy carries the list to a new server with them.
Env: TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, RELAY_SECRET, DATA_DIR (default /data), RELAY_PORT (default 8080;
not PORT, which Coolify sets on its own).
The bot must be an admin of the forum group with the right to manage topics.
"""
import hmac
import html
import json
import os
import re
import threading
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT = os.environ["TELEGRAM_CHAT_ID"]
SECRET = os.environ["RELAY_SECRET"]
STORE = os.path.join(os.environ.get("DATA_DIR", "/data"), "topics.json")
SLUG = re.compile(r"^[a-z0-9][a-z0-9_-]{0,63}$")
lock = threading.Lock()


def telegram(method, **params):
    data = urllib.parse.urlencode(params).encode()
    req = urllib.request.Request(f"https://api.telegram.org/bot{TOKEN}/{method}", data=data)
    try:
        with urllib.request.urlopen(req, timeout=15) as res:
            return json.load(res)["result"]
    except urllib.error.HTTPError as err:
        raise RuntimeError(json.load(err).get("description", f"HTTP {err.code}")) from None


def topics():
    try:
        with open(STORE) as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def topic_for(key, fresh=False):
    with lock:
        known = topics()
        if key in known and not fresh:
            return known[key]
        org, project = key.split("/")
        known[key] = telegram("createForumTopic", chat_id=CHAT, name=f"{org} · {project}")["message_thread_id"]
        tmp = STORE + ".tmp"
        with open(tmp, "w") as f:
            json.dump(known, f, indent=1)
        os.replace(tmp, STORE)
        return known[key]


def post(key, text):
    try:
        telegram("sendMessage", chat_id=CHAT, message_thread_id=topic_for(key), text=text, parse_mode="HTML",
                 disable_web_page_preview="true")
    except RuntimeError as err:
        if "thread not found" not in str(err).lower():
            raise
        # Someone deleted the topic: open a new one and send there.
        telegram("sendMessage", chat_id=CHAT, message_thread_id=topic_for(key, fresh=True), text=text,
                 parse_mode="HTML", disable_web_page_preview="true")


def render(payload):
    lines = []
    for item in (payload.get("attachments") or [])[:10]:
        title = html.escape(item.get("title") or "Error")
        link = item.get("title_link") or ""
        lines.append(f'🔴 <a href="{html.escape(link)}">{title}</a>' if link else f"🔴 <b>{title}</b>")
        if item.get("text"):
            lines.append(f"<code>{html.escape(item['text'][:300])}</code>")
        extra = [f"{html.escape(f['title'])}: {html.escape(str(f['value']))}"
                 for f in item.get("fields") or [] if f.get("title") != "Project"]
        if extra:
            lines.append(" · ".join(extra))
        lines.append("")
    return "\n".join(lines).strip() or html.escape(payload.get("text") or "GlitchTip alert")


class Handler(BaseHTTPRequestHandler):
    def reply(self, code, body=b"ok"):
        self.send_response(code)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(body)

    def authorized(self):
        key = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query).get("k", [""])[0]
        return hmac.compare_digest(key, SECRET)

    def do_GET(self):
        if self.path == "/health":
            return self.reply(200)
        if urllib.parse.urlparse(self.path).path != "/topics":
            return self.reply(404)
        if not self.authorized():
            return self.reply(403, b"forbidden")
        with lock:
            self.reply(200, json.dumps(topics()).encode())

    def import_topics(self, given):
        if not isinstance(given, dict) or not all(
                re.fullmatch(r"[a-z0-9_-]+/[a-z0-9_-]+", str(k)) and type(v) is int for k, v in given.items()):
            return self.reply(400, b"bad topic list")
        with lock:
            merged = {**given, **topics()}
            tmp = STORE + ".tmp"
            with open(tmp, "w") as f:
                json.dump(merged, f, indent=1)
            os.replace(tmp, STORE)
        self.reply(200)

    def do_POST(self):
        url = urllib.parse.urlparse(self.path)
        if not self.authorized():
            return self.reply(403, b"forbidden")
        if url.path == "/topics":
            try:
                given = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length") or 0), 1_000_000)))
            except ValueError:
                return self.reply(400, b"bad topic list")
            return self.import_topics(given)
        parts = url.path.strip("/").split("/")
        if len(parts) != 3 or parts[0] not in ("glitchtip", "topic") or not all(SLUG.match(p) for p in parts[1:]):
            return self.reply(404, b"not found")
        size = min(int(self.headers.get("Content-Length") or 0), 1_000_000)
        try:
            payload = json.loads(self.rfile.read(size) or b"{}")
            target = f"{parts[1]}/{parts[2]}"
            if parts[0] == "topic":
                topic_for(target)
                post(target, f"✅ <b>{html.escape(target)}</b> is connected: its errors land in this topic.")
            else:
                post(target, render(payload))
        except (RuntimeError, ValueError) as err:
            # Telegram's description never carries the token; the payload is not echoed.
            return self.reply(502, str(err)[:200].encode())
        self.reply(200)

    def log_message(self, fmt, *args):
        # The query string holds the shared secret: log the path only.
        print(f"{self.command} {self.path.split('?')[0]} {args[1] if len(args) > 1 else ''}", flush=True)


if __name__ == "__main__":
    os.makedirs(os.path.dirname(STORE), exist_ok=True)
    ThreadingHTTPServer(("0.0.0.0", int(os.environ.get("RELAY_PORT", "8080"))), Handler).serve_forever()
