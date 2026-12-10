"""Self-check for the GlitchTip -> Telegram relay against a fake Telegram. Run: python3 bin/test_relay.py"""
import importlib.util
import json
import os
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = tempfile.mkdtemp()
os.environ.update(TELEGRAM_BOT_TOKEN="t", TELEGRAM_CHAT_ID="1", RELAY_SECRET="s3cret", DATA_DIR=DATA)
spec = importlib.util.spec_from_file_location("relay", os.path.join(HERE, "..", "tools", "glitchtip-telegram-relay", "relay.py"))
relay = importlib.util.module_from_spec(spec)
spec.loader.exec_module(relay)

sent, opened = [], []


def fake_telegram(method, **params):
    if method == "createForumTopic":
        opened.append(params["name"])
        return {"message_thread_id": 100 + len(opened)}
    sent.append(params)
    return {}


relay.telegram = fake_telegram
server = ThreadingHTTPServer(("127.0.0.1", 0), relay.Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
BASE = f"http://127.0.0.1:{server.server_port}"


def http(method, path, body=None):
    req = urllib.request.Request(BASE + path, method=method, data=json.dumps(body).encode() if body is not None else None)
    try:
        with urllib.request.urlopen(req) as res:
            return res.status, res.read()
    except urllib.error.HTTPError as err:
        return err.code, err.read()


class RelayTest(unittest.TestCase):
    def test_wrong_secret_is_refused_everywhere(self):
        for method, path in (("GET", "/topics"), ("GET", "/topics?k=nope"), ("POST", "/topics?k=nope"),
                             ("POST", "/glitchtip/a/b?k=nope"), ("POST", "/topic/a/b")):
            self.assertEqual(http(method, path, {} if method == "POST" else None)[0], 403, f"{method} {path}")

    def test_alert_opens_one_topic_and_posts_there(self):
        before = len(opened)
        for _ in range(2):
            self.assertEqual(http("POST", "/glitchtip/acme/api?k=s3cret", {"attachments": [{"title": "Boom"}]})[0], 200)
        self.assertEqual(opened[before:], ["acme · api"])
        self.assertIn("Boom", sent[-1]["text"])

    def test_topic_list_moves_and_known_projects_keep_their_topic(self):
        http("POST", "/glitchtip/keep/me?k=s3cret", {})
        mine = json.loads(http("GET", "/topics?k=s3cret")[1])["keep/me"]
        self.assertEqual(http("POST", "/topics?k=s3cret", {"keep/me": 1, "moved/web": 77})[0], 200)
        after = json.loads(http("GET", "/topics?k=s3cret")[1])
        self.assertEqual((after["keep/me"], after["moved/web"]), (mine, 77))
        before = len(opened)
        http("POST", "/glitchtip/moved/web?k=s3cret", {})
        self.assertEqual((len(opened), sent[-1]["message_thread_id"]), (before, 77))

    def test_bad_topic_list_is_refused(self):
        for bad in ({"../x": 1}, {"a/b": "7"}, [1], {"a/b": True}):
            self.assertEqual(http("POST", "/topics?k=s3cret", bad)[0], 400, bad)

    def test_health_needs_no_secret(self):
        self.assertEqual(http("GET", "/health")[0], 200)


if __name__ == "__main__":
    unittest.main()
