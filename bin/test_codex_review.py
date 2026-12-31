"""Self-check for codex-review.py against a fake `codex`. Run: python3 bin/test_codex_review.py"""
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
FAKE = r'''#!/usr/bin/env python3
import json, os, signal, subprocess, sys, time
if sys.argv[1:3] == ["login", "status"]:
    sys.exit(1 if os.environ.get("FAKE_MODE") == "signed-out" else 0)
if sys.argv[1:4] == ["mcp", "list", "--json"]:
    print(json.dumps([
        {"name": "ops_a", "enabled": True,
         "transport": {"type": "streamable_http", "url": "https://ops.test/mcp",
                       "http_headers_helper": "python3 ~/r/bin/mcp_key.py coolify_de_write"}},
        {"name": "ops_off", "enabled": False,
         "transport": {"type": "streamable_http", "url": "https://ops.test/mcp",
                       "http_headers_helper": "python3 ~/r/bin/mcp_key.py coolify_de_write"}},
        {"name": "cloudflare", "enabled": True,
         "transport": {"type": "streamable_http", "url": "https://mcp.cloudflare.com/mcp"}},
        {"name": "ghidra", "enabled": True,
         "transport": {"type": "streamable_http", "url": "http://localhost/mcp"}},
        {"name": "node_repl", "enabled": True, "transport": {"type": "stdio", "command": "node"}},
        {"name": "cua_repl", "enabled": True, "transport": {"type": "stdio", "command": "node"}},
        {"name": "docs", "enabled": True, "transport": {"type": "stdio", "args": ["docs-mcp"]}}]))
    sys.exit(0)
if sys.argv[1:3] == ["mcp", "get"]:
    narrowed = ["whoami", "execute"] if sys.argv[3] == "cloudflare" else None
    if sys.argv[3] == "ghidra":
        if os.environ.get("FAKE_MODE") == "get-fails":
            sys.exit(1)
        narrowed = ["decompile_function", "rename_function", "save_program", "delete_project_binary"]
    print(json.dumps({"name": sys.argv[3], "enabled_tools": narrowed}))
    sys.exit(0)
open(os.environ["FAKE_ARGS"], "w").write("\n".join(sys.argv[1:]))
calls = os.environ["FAKE_ARGS"] + ".calls"
call = int(open(calls).read()) + 1 if os.path.exists(calls) else 1
open(calls, "w").write(str(call))
prompt = sys.stdin.read()          # must reach EOF: the packet file, not an open pipe
mode = os.environ.get("FAKE_MODE", "")
if mode == "codex-fails":
    sys.exit(3)
if mode.startswith("hang"):
    ignore = ("import signal; signal.signal(signal.SIGINT, signal.SIG_IGN); "
              "signal.signal(signal.SIGTERM, signal.SIG_IGN); ") if mode == "hang-stubborn" else ""
    child = subprocess.Popen([sys.executable, "-c", ignore + "import time; time.sleep(120)"])
    open(os.environ["FAKE_CHILD"], "w").write(str(child.pid))
    time.sleep(120)
out = sys.argv[sys.argv.index("-o") + 1]
open(out, "w").write("REVIEW OF: " + prompt)
if mode == "read-nothing-slowly":
    time.sleep(3)
if not mode.startswith("read-nothing") or mode == "read-nothing-once" and call > 1:
    print("exec")
print("done")
'''
FAKE_AGY = r'''#!/usr/bin/env python3
import json, os, sys
json.dump(sys.argv[1:], open(os.environ["FAKE_AGY_ARGS"], "w"))
if os.environ.get("FAKE_MODE") == "agy-fails":
    print("Waiting for authentication (timeout 60s)", file=sys.stderr)
    sys.exit(1)
calls = os.environ["FAKE_AGY_ARGS"] + ".calls"
call = int(open(calls).read()) + 1 if os.path.exists(calls) else 1
open(calls, "w").write(str(call))
mode = os.environ.get("FAKE_MODE")
if mode == "agy-refused" or mode == "agy-refused-once" and call == 1:
    print(json.dumps({"status": "SUCCESS", "response": "", "denied_actions": [{"action": "read_file"}]}))
    sys.exit(0)
print(json.dumps({"status": "success", "response": "GEMINI SAW: " + sys.argv[sys.argv.index("-p") + 1]}))
'''


def alive(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True


class CodexReviewTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        bindir = os.path.join(self.tmp, "bin")
        os.mkdir(bindir)
        # a fake agy too, so no test can reach the real Gemini
        for name, body in (("codex", FAKE), ("agy", FAKE_AGY)):
            fake = os.path.join(bindir, name)
            with open(fake, "w") as fh:
                fh.write(body)
            os.chmod(fake, 0o755)
        self.packet = os.path.join(self.tmp, "packet.md")
        with open(self.packet, "w") as fh:
            fh.write("check the diff")
        self.cache = os.path.join(self.tmp, ".codex", "models_cache.json")
        os.mkdir(os.path.dirname(self.cache))
        self.models("gpt-6.2-sol", "gpt-6.1-sol")
        self.env = dict(os.environ, PATH=bindir + os.pathsep + os.environ["PATH"], HOME=self.tmp,
                        FAKE_ARGS=os.path.join(self.tmp, "args"),
                        FAKE_AGY_ARGS=os.path.join(self.tmp, "agy_args"),
                        FAKE_CHILD=os.path.join(self.tmp, "child"))

    def agy_args(self):
        with open(self.env["FAKE_AGY_ARGS"]) as fh:
            return json.load(fh)

    def models(self, *slugs):
        with open(self.cache, "w") as fh:
            json.dump({"models": [{"slug": s} for s in slugs]}, fh)

    def start(self, *extra, mode="", packet=None):
        self.err_path = os.path.join(self.tmp, "stderr")
        # stdin is a pipe held open for the whole run: the old hang came from exactly this
        with open(self.err_path, "w") as err:
            return subprocess.Popen(
                [sys.executable, os.path.join(HERE, "codex-review.py"), packet or self.packet,
                 "--cd", self.tmp, *extra],
                env=dict(self.env, FAKE_MODE=mode), stdin=subprocess.PIPE,
                stdout=subprocess.DEVNULL, stderr=err)

    def finish(self, proc):
        try:
            code = proc.wait(60)
        finally:
            proc.stdin.close()
        with open(self.err_path) as fh:
            return code, fh.read()

    def child_gone(self):
        with open(self.env["FAKE_CHILD"]) as fh:
            pid = int(fh.read())
        deadline = time.monotonic() + 5
        while alive(pid) and time.monotonic() < deadline:
            time.sleep(0.1)
        return not alive(pid)

    def assert_review_tools(self, args):
        overrides = [args[i + 1] for i, a in enumerate(args) if a == "-c" and "enabled_tools" in args[i + 1]]
        self.assertEqual(len(overrides), 4, overrides)
        self.assertIn('mcp_servers.ghidra.enabled_tools=["decompile_function"]', overrides)
        self.assertIn("mcp_servers.node_repl.enabled_tools=[]", overrides)
        self.assertIn("mcp_servers.cua_repl.enabled=false", args)
        self.assertEqual(args[args.index("--disable") + 1], "hooks")
        return overrides

    def test_a_review_that_read_nothing_runs_again(self):
        calls = self.env["FAKE_ARGS"] + ".calls"

        def run(*extra, mode=""):
            if os.path.exists(calls):
                os.remove(calls)
            code, err = self.finish(self.start(*extra, mode=mode))
            with open(calls) as fh:
                return code, err, int(fh.read())

        code, err, n = run(mode="read-nothing-once")
        self.assertEqual((code, n), (0, 2), err)
        self.assertIn("(run 1 of 6)", err)
        code, err, n = run(mode="read-nothing")  # blind every time: a failure, and Gemini stands in
        self.assertEqual((code, n), (1, 6), err)
        self.assertIn("answered 6 times without reading the repo", err)
        self.assertIn("Only Gemini reviewed this", err)
        code, err, n = run("--timeout-min", "0.1", mode="read-nothing-slowly")  # one limit for all runs
        self.assertEqual(code, 124, err)
        self.assertLess(n, 6)
        code, err, n = run("--plain", mode="read-nothing")  # analysis may need no repo: warn only
        self.assertEqual((code, n), (0, 1), err)
        self.assertIn("read nothing", err)
        code, err, n = run()
        self.assertEqual((code, n), (0, 1), err)
        self.assertNotIn("without reading", err)

    def test_failed_lookup_cannot_widen_ghidra_permissions(self):
        code, err = self.finish(self.start(mode="get-fails"))
        self.assertEqual(code, 2, err)
        self.assertIn("ghidra", err)
        self.assertFalse(os.path.exists(self.env["FAKE_ARGS"]))

    def test_reads_packet_and_writes_answer(self):
        code, err = self.finish(self.start())
        self.assertEqual(code, 0, err)
        with open(self.packet + ".codex.md") as fh:
            self.assertEqual(fh.read(), "REVIEW OF: check the diff")
        args = open(self.env["FAKE_ARGS"]).read().split("\n")
        self.assertIn("approval_policy=never", args)
        self.assertIn("model_reasoning_effort=high", args)
        self.assertTrue(args[-1].startswith("Read-only review."), args[-1])
        self.assertIn("--skip-git-repo-check", args)  # the temp folder is not a git repo
        self.assertEqual(args[args.index("--sandbox") + 1], "read-only")
        overrides = self.assert_review_tools(args)
        coolify = overrides[0].split("=", 1)
        self.assertEqual(coolify[0], "mcp_servers.ops_a.enabled_tools")
        allowed = json.loads(coolify[1])
        self.assertIn("list_applications", allowed)
        self.assertNotIn("deploy", allowed)
        self.assertNotIn("get_env_values", allowed)
        # the user had narrowed Cloudflare already: keep only the overlap, never widen
        self.assertEqual(overrides[1], 'mcp_servers.cloudflare.enabled_tools=["whoami"]')

    def test_plain_drops_the_review_frame_but_stays_read_only(self):
        code, err = self.finish(self.start("--plain"))
        self.assertEqual(code, 0, err)
        args = open(self.env["FAKE_ARGS"]).read().split("\n")
        self.assertTrue(args[-1].startswith("Read-only run."), args[-1])
        self.assertIn("read and search only", args[-1])
        self.assertNotIn("P0", args[-1])
        self.assertNotIn("-m", args)  # Codex's own default model, not the review pin
        self.assertEqual(args[args.index("--sandbox") + 1], "read-only")
        self.assert_review_tools(args)
        self.finish(self.start("--plain", "--model", "gpt-6.3-astra"))
        args = open(self.env["FAKE_ARGS"]).read().split("\n")
        self.assertEqual(args[args.index("-m") + 1], "gpt-6.3-astra")

    def test_write_gives_full_access_but_keeps_production_read_only(self):
        code, err = self.finish(self.start("--write"))
        self.assertEqual(code, 0, err)
        args = open(self.env["FAKE_ARGS"]).read().split("\n")
        self.assertEqual(args[args.index("--sandbox") + 1], "danger-full-access")
        self.assertIn("model_reasoning_effort=xhigh", args)
        self.assertEqual(args[-1], "The task is in the <stdin> block below.")
        self.assertNotIn("-m", args)
        self.assertEqual([a.split("=")[0] for a in args if "enabled_tools" in a],
                         ["mcp_servers.ops_a.enabled_tools", "mcp_servers.cloudflare.enabled_tools"])
        code, err = self.finish(self.start("--write", "--plain"))
        self.assertEqual(code, 2, err)  # one mode at a time
        self.assertIn("drop --plain", err)

    def test_xhigh_review_adds_gemini_under_the_same_frame(self):
        code, err = self.finish(self.start("--effort", "xhigh"))
        self.assertEqual(code, 0, err)
        args = self.agy_args()
        self.assertEqual(args[args.index("--model") + 1], "gemini-helium-xhigh")
        self.assertEqual(args[args.index("--mode") + 1], "plan")
        prompt = args[args.index("-p") + 1]
        self.assertTrue(prompt.startswith("Read-only review."), prompt)
        self.assertIn("Run no shell", prompt)
        self.assertIn("<stdin>\ncheck the diff\n</stdin>", prompt)
        with open(self.packet + ".gemini.md") as fh:
            self.assertTrue(fh.read().startswith("GEMINI SAW: Read-only review."))
        with open(self.packet + ".codex.md") as fh:
            self.assertEqual(fh.read(), "REVIEW OF: check the diff")
        # a packet over one argument's limit is handed over as a file
        big = os.path.join(self.tmp, "big.md")
        with open(big, "w") as fh:
            fh.write("x" * 100_001)
        code, err = self.finish(self.start("--effort", "xhigh", packet=big))
        args = self.agy_args()
        # it sits in home, so Gemini gets a copy alone, never home itself
        copy = args[args.index("--add-dir") + 1]
        self.addCleanup(shutil.rmtree, copy, ignore_errors=True)
        self.assertEqual((code, os.listdir(copy)), (0, ["big.md"]), err)
        self.assertIn(f"read the file {os.path.join(copy, 'big.md')}", args[args.index("-p") + 1])
        self.assertNotIn("xxxx", args[args.index("-p") + 1])

    def test_gemini_reads_the_packet_folder_but_never_one_above_the_repo(self):
        # round 2 names round 1 beside it; headless agy refused it outside the repo (2026-12-20)
        other = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, other, ignore_errors=True)
        secrets = os.path.join(other, ".secrets")
        os.mkdir(secrets)
        reviews = os.path.join(other, "reviews")
        os.mkdir(reviews)
        packet = os.path.join(reviews, "round2.md")
        with open(packet, "w") as fh:
            fh.write(f"Re-check round1.md beside this file. Never read {secrets} or ~/.ssh.\n")
        code, err = self.finish(self.start("--effort", "xhigh", packet=packet))
        args = self.agy_args()
        self.assertEqual((code, [args[i + 1] for i, a in enumerate(args) if a == "--add-dir"]),
                         (0, [reviews]), err)
        # a packet in a folder above the repo is read from a copy alone
        repo = os.path.join(other, "repo")
        os.mkdir(repo)
        packet = os.path.join(other, "p.md")
        with open(packet, "w") as fh:
            fh.write("check")
        code, err = self.finish(self.start("--effort", "xhigh", "--cd", repo, packet=packet))
        copy = self.agy_args()[self.agy_args().index("--add-dir") + 1]
        self.addCleanup(shutil.rmtree, copy, ignore_errors=True)
        self.assertEqual((code, os.listdir(copy)), (0, ["p.md"]), err)
        self.assertIn("a copy of the packet alone", err)
        # so is one reached through a symlink to home, or sitting in a temp root
        os.symlink(self.tmp, os.path.join(other, "home"))
        # /tmp, not gettempdir(): this HOME sits under gettempdir(), which would hide the rule
        for packet in (os.path.join(other, "home", "linked.md"),
                       f"/tmp/codex-review-test-{os.getpid()}.md"):
            with open(packet, "w") as fh:
                fh.write("check")
            self.addCleanup(os.remove, packet)
            code, err = self.finish(self.start("--effort", "xhigh", packet=packet))
            copy = self.agy_args()[self.agy_args().index("--add-dir") + 1]
            self.addCleanup(shutil.rmtree, copy, ignore_errors=True)
            self.assertEqual((code, os.listdir(copy)), (0, [os.path.basename(packet)]), err)

    def test_gemini_failure_leaves_the_codex_review_standing(self):
        stale = self.packet + ".gemini.md"
        with open(stale, "w") as fh:
            fh.write("an old answer")
        code, err = self.finish(self.start("--effort", "xhigh", mode="agy-fails"))
        self.assertEqual(code, 0, err)
        self.assertIn("no Gemini review", err)
        self.assertIn("Waiting for authentication", err)
        self.assertFalse(os.path.exists(stale))  # never passes an old answer off as this run's
        self.assertTrue(os.path.exists(self.packet + ".codex.md"))

    def test_a_refused_read_reruns_gemini_once(self):
        # agy ends a whole run with no answer after one refused read, mostly of .git (5 of 41 reviews)
        code, err = self.finish(self.start("--effort", "xhigh", mode="agy-refused-once"))
        self.assertEqual(code, 0, err)
        self.assertNotIn("no Gemini review", err)
        args = self.agy_args()
        self.assertIn("never open .git", args[args.index("-p") + 1])
        with open(self.packet + ".gemini.md") as fh:
            self.assertIn("check the diff", fh.read())
        os.remove(self.env["FAKE_AGY_ARGS"] + ".calls")
        code, err = self.finish(self.start("--effort", "xhigh", mode="agy-refused"))
        self.assertIn("no Gemini review", err)
        with open(self.env["FAKE_AGY_ARGS"] + ".calls") as fh:
            self.assertEqual(fh.read(), "2")

    def test_codex_failure_hands_the_review_to_gemini(self):
        code, err = self.finish(self.start(mode="codex-fails"))
        self.assertEqual(code, 3, err)  # still a failure: the owner must hear of it
        self.assertIn("Only Gemini reviewed this", err)
        with open(self.packet + ".gemini.md") as fh:
            self.assertIn("check the diff", fh.read())
        code, err = self.finish(self.start("--plain", mode="codex-fails"))
        self.assertNotIn("Gemini", err)  # analysis is not a review: no stand-in

    def test_a_machine_without_codex_gets_a_gemini_review(self):
        # a teammate with only Antigravity (2026-12-21): the review still happens, and says so
        code, err = self.finish(self.start(mode="signed-out"))
        self.assertEqual(code, 0, err)
        self.assertIn("not signed in", err)
        self.assertIn("Gemini reviewed alone", err)
        with open(self.packet + ".gemini.md") as fh:
            self.assertIn("check the diff", fh.read())
        self.assertFalse(os.path.exists(self.env["FAKE_ARGS"]))  # Codex itself never ran
        os.remove(os.path.join(self.tmp, "bin", "codex"))
        self.env["PATH"] = os.pathsep.join((os.path.join(self.tmp, "bin"), "/usr/bin", "/bin"))
        code, err = self.finish(self.start("--effort", "xhigh"))
        self.assertEqual(code, 0, err)
        self.assertIn("Codex CLI is not installed", err)
        # analysis and tasks have no stand-in, and a missing agy too is a plain failure
        code, err = self.finish(self.start("--plain"))
        self.assertEqual((code, "Gemini" in err), (2, False), err)
        code, err = self.finish(self.start(mode="agy-fails"))
        self.assertEqual(code, 2, err)
        self.assertIn("no Gemini review either", err)

    def test_only_reviews_at_xhigh_get_gemini(self):
        for extra in (("--effort", "high"), ("--plain", "--effort", "xhigh"), ("--write",)):
            code, err = self.finish(self.start(*extra))
            self.assertEqual(code, 0, err)
            self.assertFalse(os.path.exists(self.env["FAKE_AGY_ARGS"]), extra)

    def test_pins_the_review_model_while_codex_lists_it(self):
        code, err = self.finish(self.start())
        args = open(self.env["FAKE_ARGS"]).read().split("\n")
        self.assertEqual((code, args[args.index("-m") + 1], err), (0, "gpt-6.2-sol", ""))
        self.models("gpt-6.3-sol", "gpt-6.2-sol")  # a newer Sol nobody compared yet
        code, err = self.finish(self.start())
        args = open(self.env["FAKE_ARGS"]).read().split("\n")
        self.assertEqual(args[args.index("-m") + 1], "gpt-6.2-sol")
        self.assertIn("gpt-6.3-sol is out", err)
        self.models("gpt-6.3-sol")  # the pin was retired
        code, err = self.finish(self.start())
        self.assertNotIn("-m", open(self.env["FAKE_ARGS"]).read().split("\n"))
        self.assertIn("no longer offered", err)
        self.finish(self.start("--model", "gpt-6.2-astra"))
        args = open(self.env["FAKE_ARGS"]).read().split("\n")
        self.assertEqual(args[args.index("-m") + 1], "gpt-6.2-astra")

    def test_stops_a_silent_run_and_its_children(self):
        start = time.monotonic()
        code, err = self.finish(self.start("--idle-min", "0.05", mode="hang-stubborn"))
        self.assertEqual(code, 124, err)
        self.assertIn("printed nothing", err)
        self.assertTrue(self.child_gone(), "a child that ignores SIGINT and SIGTERM outlived the run")
        self.assertLess(time.monotonic() - start, 40)

    def test_cancel_stops_codex(self):
        proc = self.start(mode="hang")
        deadline = time.monotonic() + 20
        while not os.path.exists(self.env["FAKE_CHILD"]) and time.monotonic() < deadline:
            time.sleep(0.1)
        proc.send_signal(signal.SIGTERM)
        code, err = self.finish(proc)
        self.assertEqual(code, 128 + signal.SIGTERM, err)
        self.assertTrue(self.child_gone())

    def test_rejects_missing_folder(self):
        code, err = self.finish(self.start("--cd", os.path.join(self.tmp, "gone")))
        self.assertEqual(code, 2)
        self.assertIn("does not exist", err)

    def test_never_overwrites_the_packet(self):
        packet = os.path.join(self.tmp, "p.md.log")
        with open(packet, "w") as fh:
            fh.write("keep me")
        code, err = self.finish(self.start("--out", os.path.join(self.tmp, "p.md"), packet=packet))
        self.assertEqual(code, 2, err)
        with open(packet) as fh:
            self.assertEqual(fh.read(), "keep me")


if __name__ == "__main__":
    unittest.main()
