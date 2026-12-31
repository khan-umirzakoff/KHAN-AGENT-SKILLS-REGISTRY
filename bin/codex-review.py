#!/usr/bin/env python3
"""Run a read-only Codex review from a packet file without the known hangs.

Usage: codex-review PACKET [--effort high] [--cd DIR] [--out FILE] [--model M] [--plain | --write]
                           [--timeout-min 45] [--idle-min 15]

--plain is for work that is not a review (analysis, research, CS2 reverse engineering): the
packet goes under the read-only rule alone, on Codex's own default model unless --model.
--write is for a task the owner gave Codex to carry out: full access in the --cd folder (use a
worktree of its own), the packet alone as the prompt, never the review frame, so it needs no
--plain (which means read-only). Coolify and Cloudflare stay read-only.
A review at --effort xhigh or max (money, permissions, migrations, security) also runs a Gemini
review of the same packet under the same frame, in parallel; its answer lands in
<packet>.gemini.md. When Codex fails at any effort, or the machine has no Codex or its sign-in,
Gemini reviews alone. Either is reported, never silent. A review in which Codex ran no command
and called no tool runs again, up to BLIND_RUNS times in all; still blind counts as a failure.

What it fixes (seen in past sessions):
- `codex exec` waits on stdin forever when the prompt is an argument and stdin stays open:
  the packet is always fed from its file.
- Codex refuses to start outside a git repo, in a deleted worktree or when signed out:
  the folder and the sign-in are checked up front.
- A stalled run sits silent for hours: its whole process group is stopped after --idle-min
  without output or --timeout-min in total, and when the wrapper itself is cancelled.
The reviewer keeps the user's MCP servers and plugins for context. Its shell is read-only,
Coolify, Cloudflare and Ghidra expose only reading tools, Node REPL exposes none, and computer
use and the user's hooks are off.
These limits apply to this run alone, leaving the user's config untouched.
Exit codes: 0 done, 2 bad input or setup, 124 stopped by a time limit, 128+N killed by
signal N, else Codex's own. Run it as a background command and wait for it to finish;
the answer lands in --out.
"""
import argparse
import json
import math
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

EFFORTS = ("low", "medium", "high", "xhigh", "max")
SAFETY = ("Do not change files, and do not call any tool that writes, deploys, restarts, sends "
          "messages or changes settings or data (Coolify, Cloudflare, Telegram, GitHub and the "
          "like): read and search only. ")
# Owner, 2026-12-18: analysis and CS2 reverse engineering get the goal and context alone; the
# review frame below narrowed a direction review to bug reports.
PLAIN = "Read-only run. " + SAFETY + "The request is in the <stdin> block below."
WRITE = "The task is in the <stdin> block below."
# Owner, 2026-12-20: the goal first and the reviewer's own view, so it is not boxed into a
# checklist. On the four benchmark commits Sol found 9 and Helium 11 of 12 bugs, against 8 and 6,
# 12 and 7 with the old checklist; 2 of 31 'Your view' points changed a decision, none was wrong.
READ_ONLY = ("Read-only review. " + SAFETY +
             "The change below goes into a product a small team ships and then maintains for "
             "years. First say in one sentence what the change is for. Then find what would hurt "
             "its users, their money or data, or the people who maintain it, from every side the "
             "change touches: for example two parallel requests or a repeated callback where it "
             "writes money, a balance or a delivery; the version running now beside it (old "
             "instances on the new schema, deployed clients on the new API) where the project is "
             "already live; who may call it. "
             # Owner, 2026-12-08: unproven findings send agreeable implementers into edge-case loops.
             "Report only findings you confirmed in the code, each with a concrete failure "
             "(input or state -> wrong result) and a severity: P0 data loss, security hole, wrong "
             "money or production down; P1 a bug a user hits on a normal path; P2 a real bug on a "
             "rare path. Put anything plausible but unproven, an older bug the change did not "
             "cause (unless P0) and hardening nobody needs yet in one line each under 'Not acted "
             "on'. Last, under 'Your view', in at most five lines and as opinion: is this the right "
             "approach, is anything the request needed missing, and is there a simpler route or a "
             "maintained library for what was written by hand. If nothing qualifies, say so; do "
             "not pad. The review request is in the <stdin> block below.")
CHECK_TIMEOUT_S = 60
# Owner, 2026-12-08: a new Sol becomes the reviewer only after an A/B on real packets, never by
# a silent upgrade. 6.2 beat 6.1 on our money diffs (8 of 9 later-fixed bugs against 3) at three
# times the findings. After an A/B set both lines below.
# 2026-12-13: 6.3-astra (medium and high) found 6 of 11 later-fixed bugs in three real commits,
# 6.2-sol high found 9 and 8, at three times Astra-medium's tokens; Astra missed both permission
# bugs of the API-key commit. The pin stays. Test checkouts must be shallow with no remote: with
# the real history in reach Sol read the later fixes and a first round proved nothing.
# 2026-12-20, 4 commits x 2 runs, 12 later-fixed bugs: Astra-medium 18 of 24, Sol-high 14 (one
# run hit the 5-hour limit). Both rounds together: Sol 31 of 46, Astra 30, at 4x Sol's credits per
# token. The pin stays; the gain is another vendor: Helium found 3 bugs that Sol and Astra missed
# in all 8 runs, so Sol+Helium caught 20 of 24, Sol+Astra 18.
REVIEW_MODEL = "gpt-6.2-sol"
JUDGED = (6, 2)
GEMINI_MODEL = "gemini-helium-xhigh"
# Sol often answers from the packet alone (40 of 123 runs, 2026-12-19..22), as others report too
# (openai/codex#65207). Such a run takes some 12 s, so several are cheap, and the review must not
# hang on Gemini's quota (owner, 2026-12-22).
BLIND_RUNS = 6
# A shell call or a read it cannot get approved ends an agy run with an empty answer.
GEMINI_ASK = ("Run no shell command, git included; read files with your file tools only, inside the "
              "folders you were given, and never open .git: one refused read ends this run with no "
              "answer. Write the review as your final answer.")
ARG_LIMIT = 100_000  # Linux refuses one argument over 128 KiB
# Reading tools per server, matched by what the server runs rather than its name. An allow-list,
# so a tool added by an update stays hidden from reviewers until it is listed here.
# Coolify: tools its own MCP (4.7.13) annotates readOnlyHint, without `get_env_values`, which prints secrets.
# Its address is private, so it is known by the helper that gives it its key.
# Cloudflare: tools whose descriptions only read; `execute` and `submit_feedback` are left out.
READ_TOOLS = {
    "mcp_key.py coolify_": [
        "coolify_help", "get_infrastructure_overview", "search_resources",
        "list_unhealthy_resources", "get_current_team", "list_team_members", "list_servers",
        "get_server", "get_server_domains", "get_server_resources", "list_destinations",
        "get_destination", "list_projects", "get_project", "get_environment",
        "list_resources", "list_applications", "get_application",
        "list_application_previews", "list_databases", "get_database",
        "list_database_backups", "list_backup_executions", "list_services", "get_service",
        "list_service_applications", "get_service_application", "list_service_databases",
        "get_service_database", "list_deployments", "get_deployment", "get_logs",
        "list_env_keys", "list_shared_env_keys", "list_storages", "list_resource_tags",
        "list_scheduled_tasks", "list_scheduled_task_executions", "list_tags",
        "list_github_apps", "list_github_repositories", "list_github_branches",
        "get_database_import", "list_service_templates", "get_application_preview",
        "list_rollback_images", "list_audit_events", "get_server_metrics",
        "get_vulnerabilities"],
    "mcp.cloudflare.com": ["d1_studio", "docs", "search", "usage_alert", "whoami"],
}


# Ghidra can use a generic HTTP endpoint. Node REPL has no reading tools.
REVIEW_TOOLS = {
    "ghidra": [
        "list_project_binaries", "list_project_binary_metadata", "list_open_programs",
        "list_exports", "list_imports", "list_xrefs", "gen_callgraph", "decompile_function",
        "read_bytes", "search_code", "search_strings", "search_symbols_by_name"],
    "node_repl": [],
    "cua_repl": [],  # computer use: it drives the user's apps and browser, outside the sandbox
}


class Cancelled(Exception):
    def __init__(self, signum):
        super().__init__(signum)
        self.signum = signum


def fail(msg, code=2):
    print(f"codex-review: {msg}", file=sys.stderr)
    sys.exit(code)


def quick(cmd, cwd):
    """Run a short check; a stall or crash counts as a failure, never as a hang."""
    try:
        return subprocess.run(cmd, cwd=cwd, stdin=subprocess.DEVNULL, capture_output=True,
                              text=True, timeout=CHECK_TIMEOUT_S)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return subprocess.CompletedProcess(cmd, 1, "", str(exc))


def read_only_overrides(cwd, *, write):
    """`-c` flags that narrow matching MCP servers to their reading tools for this run only."""
    r = quick(["codex", "mcp", "list", "--json"], cwd)
    try:
        servers = json.loads(r.stdout) if r.returncode == 0 else None
    except ValueError:
        servers = None
    if not isinstance(servers, list):
        fail("could not read Codex's MCP servers, so write tools could not be hidden")
    flags = []
    for server in servers:
        transport = json.dumps(server.get("transport") or {})
        tools = next((t for marker, t in READ_TOOLS.items() if marker in transport), None)
        if not write and server.get("name") in REVIEW_TOOLS:
            tools = REVIEW_TOOLS[server["name"]]
        if tools is None or not server.get("enabled"):
            continue
        name = server["name"]
        if name == "cua_repl":
            # A plugin adds it, so `enabled` alone is refused: an entry of ours needs a command.
            flags += ["-c", f'mcp_servers.{name}.command="true"', "-c", f"mcp_servers.{name}.enabled=false"]
            continue
        g = quick(["codex", "mcp", "get", name, "--json"], cwd)
        if g.returncode != 0:
            fail(f"could not read the MCP server {name}")
        try:
            narrowed = json.loads(g.stdout).get("enabled_tools")
        except ValueError:
            fail(f"could not read the MCP server {name}")
        allowed = [t for t in tools if narrowed is None or t in narrowed]  # never widen
        flags += ["-c", f"mcp_servers.{name}.enabled_tools={json.dumps(allowed)}"]
    return flags


def review_model():
    """The pinned model while Codex lists it, and a note when the pin needs a human look."""
    pin = REVIEW_MODEL
    try:
        with open(os.path.expanduser("~/.codex/models_cache.json")) as fh:
            slugs = [m["slug"] for m in json.load(fh)["models"]]
    except (OSError, ValueError, KeyError, TypeError):
        return pin, None  # no list to check against: try the pin
    if pin not in slugs:
        return None, f"{pin} is no longer offered: using Codex's default model"
    newer = [s for s in slugs if (m := re.fullmatch(r"gpt-(\d+)(?:\.(\d+))?-sol", s))
             and (int(m[1]), int(m[2] or 0)) > JUDGED]
    if newer:
        return pin, (f"{newer[0]} is out: reviews stay on {pin} until an A/B "
                     "on real packets; tell the owner")
    return pin, None


def build_command(args, workdir, git_ok, overrides):
    sandbox = "danger-full-access" if args.write else "read-only"
    cmd = ["codex", "exec", "--sandbox", sandbox, "--ephemeral", "--color", "never",
           "-c", "approval_policy=never", "-c", f"model_reasoning_effort={args.effort}",
           "-C", workdir, "-o", args.out, *overrides]
    if not args.write:
        # Sol read nothing in 17 of 28 runs of one packet; without hooks, computer use or both, in 8
        # of 32 (2026-12-22). A clean CODEX_HOME did better (1 of 28, Astra's find), but Codex
        # renames a refreshed auth.json over the link to it, which can sign the user out.
        cmd += ["--disable", "hooks"]
    if args.model:
        cmd += ["-m", args.model]
    if not git_ok:
        cmd.append("--skip-git-repo-check")
    # Codex appends stdin, which is the packet file, as a <stdin> block
    cmd.append(WRITE if args.write else PLAIN if args.plain else READ_ONLY)
    return cmd


def gemini_folder(packet, workdir):
    """The folder Gemini may read besides workdir, and the packet's path in it.

    A round-2 packet sits beside round 1, and headless agy refuses any read outside its folders
    (two reviews lost, 2026-12-20). Home, the folders above it or the repo and the temp roots
    hold every secret or other sessions' files, so a packet there is read from a copy alone.
    same_file also catches another case spelling or a symlink of those folders.
    """
    folder = os.path.dirname(packet)
    home = Path(os.path.expanduser("~")).resolve()
    shared = [home, *home.parents, *Path(workdir).resolve().parents,
              "/tmp", "/var/tmp", tempfile.gettempdir()]
    if not any(same_file(folder, d) for d in shared):
        return folder, packet
    print("codex-review: Gemini reads a copy of the packet alone, since its folder is home, a temp "
          "root or above the repo; files it names belong in a folder of their own",
          file=sys.stderr, flush=True)
    copy = tempfile.mkdtemp(prefix="codex-review-")  # shortcut: left to the OS temp cleanup
    return copy, shutil.copy(packet, copy)


def start_gemini(packet, workdir, out):
    """Start the parallel Gemini review; returns (proc, None) or (None, why it did not start)."""
    if not shutil.which("agy"):
        return None, "agy is not installed"
    with open(packet, errors="replace") as fh:
        body = fh.read()
    folder, readable = gemini_folder(packet, workdir)
    if len(body.encode()) > ARG_LIMIT:
        body = f"The review request is too long to inline: read the file {readable}."
    prompt = f"{READ_ONLY} {GEMINI_ASK}\n\n<stdin>\n{body}\n</stdin>\n"
    for path in (out, out + ".json"):
        if os.path.lexists(path):
            os.remove(path)
    with open(out + ".json", "wb") as stdout, open(out + ".log", "wb") as stderr:
        return subprocess.Popen(
            ["agy", "-p", prompt, "--mode", "plan", "--model", GEMINI_MODEL,
             "--output-format", "json", "--add-dir", folder],
            cwd=workdir, stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr,
            start_new_session=True), None


def finish_gemini(proc, out, timeout_s):
    """Wait for the Gemini review and write its answer; returns None or why there is none."""
    # agy prints its JSON only at the end, so silence is not a stall: total time alone counts.
    code, reason = watch(proc, out + ".json", time.monotonic(), timeout_s, timeout_s)
    if reason:
        return f"stopped: it {reason}"
    try:
        with open(out + ".json") as fh:
            text = json.load(fh).get("response")
    except (OSError, ValueError, AttributeError):
        text = None
    if code != 0 or not isinstance(text, str) or not text.strip():
        return f"agy exited with {code} and no answer:\n{tail(out + '.log', 5)}"
    with open(out, "w") as fh:
        fh.write(text)
    return None


def answer_gemini(proc, packet, workdir, out, running, deadline):
    """finish_gemini, run once more when agy ended on a refused read (5 of 41 reviews, 2026-12)."""
    note = finish_gemini(proc, out, max(1.0, deadline - time.monotonic()))
    try:
        with open(out + ".json") as fh:
            refused = json.load(fh).get("denied_actions")
    except (OSError, ValueError, AttributeError):
        refused = None
    if not (note and refused) or time.monotonic() >= deadline:
        return note
    print("codex-review: Gemini was refused a read and gave no answer; it runs once more",
          file=sys.stderr, flush=True)
    try:
        proc, note = start_gemini(packet, workdir, out)
    except OSError as exc:
        return f"cannot start agy: {exc}"
    if not proc:
        return note
    running.append(proc)
    return finish_gemini(proc, out, max(1.0, deadline - time.monotonic()))


def stop_group(proc, grace_s=5.0):
    """INT the whole group (Codex then stops its own commands), TERM, KILL, reap the leader.

    shortcut: a command Codex started in its own session outlives a KILL; upgrade to a
    process-tree walk if leftovers ever show up (the sandbox keeps them read-only)."""
    for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGKILL):
        try:
            os.killpg(proc.pid, sig)
        except ProcessLookupError:
            break
        deadline = time.monotonic() + grace_s
        while time.monotonic() < deadline:
            proc.poll()
            try:
                os.killpg(proc.pid, 0)
            except ProcessLookupError:
                break
            time.sleep(0.2)
        else:
            continue
        break
    proc.wait()


def watch(proc, log_path, start, timeout_s, idle_s, poll_s=5.0):
    """Wait for proc; stop its group on idle timeout or timeout_s after start. Returns (code, reason)."""
    last_change = time.monotonic()
    last_size = -1
    while True:
        code = proc.poll()
        if code is not None:
            return code, None
        now = time.monotonic()
        size = os.path.getsize(log_path) if os.path.exists(log_path) else 0
        if size != last_size:
            last_size, last_change = size, now
        reason = None
        if now - start > timeout_s:
            reason = f"ran longer than {timeout_s / 60:g} min"
        elif now - last_change > idle_s:
            reason = f"printed nothing for {idle_s / 60:g} min"
        if reason:
            stop_group(proc)
            return 124, reason
        time.sleep(min(poll_s, idle_s, timeout_s))


def tail(path, n=15):
    try:
        with open(path, errors="replace") as fh:
            return "".join(fh.readlines()[-n:])
    except OSError:
        return ""


def read_nothing(path):
    """True when Codex ran no command and called no tool: a quiet refusal reads like an answer."""
    try:
        with open(path, errors="replace") as fh:
            return not any(line == "exec\n" or (line.startswith("mcp: ") and line.rstrip().endswith(" started"))
                           for line in fh)
    except OSError:
        return False


def same_file(a, b):
    if os.path.realpath(a) == os.path.realpath(b):
        return True
    try:
        return os.path.samefile(a, b)
    except OSError:
        return False


def positive_minutes(text):
    value = float(text)
    if not math.isfinite(value) or value <= 0:
        raise argparse.ArgumentTypeError("must be a positive number of minutes")
    return value


def main(argv=None):
    p = argparse.ArgumentParser(prog="codex-review", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("packet", help="file with the review request (never stdin)")
    p.add_argument("--effort", choices=EFFORTS, help="default: high; xhigh with --write")
    p.add_argument("--cd", help="folder Codex reads (default: current)")
    p.add_argument("--out", help="answer file (default: <packet>.codex.md)")
    p.add_argument("--model", help="default: the pinned REVIEW_MODEL; with --plain, Codex's own")
    p.add_argument("--plain", action="store_true",
                   help="not a review (analysis, research, reverse engineering): send the packet "
                        "under the read-only rule alone, without the review's findings frame")
    p.add_argument("--write", action="store_true",
                   help="a task the owner gave Codex: full access in --cd, the packet alone as the "
                        "prompt (never the review frame)")
    p.add_argument("--timeout-min", type=positive_minutes, default=45)
    p.add_argument("--idle-min", type=positive_minutes, default=15)
    args = p.parse_args(argv)
    if args.plain and args.write:
        # An agent reading "not a review: --plain" added both to a write task (2026-12-20).
        p.error("--plain is read-only and --write is not; --write already sends the packet "
                "without the review frame, so drop --plain")
    # OpenAI names xhigh for long agentic runs; a review or an analysis needs less.
    args.effort = args.effort or ("xhigh" if args.write else "high")

    def cancel(signum, _frame):
        raise Cancelled(signum)

    # From here on a cancel stops whatever runs: subprocess.run kills its own check,
    # and the review's process group is stopped below.
    for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, cancel)
    running = []
    try:
        return review(args, running)
    except Cancelled as exc:
        for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
            signal.signal(sig, signal.SIG_IGN)  # a second Ctrl-C must not skip the cleanup
        for proc in running:
            stop_group(proc)
        fail("cancelled; Codex was stopped", 128 + exc.signum)
    finally:
        for proc in running:  # a Codex failure must not leave the Gemini review running
            if proc.poll() is None:
                stop_group(proc)


def gemini_alone(packet, workdir, args, running, why):
    """A machine without Codex (a teammate with only Antigravity) still gets a review, said aloud."""
    out = packet + ".gemini.md"
    try:
        proc, note = start_gemini(packet, workdir, out)
    except OSError as exc:
        proc, note = None, f"cannot start agy: {exc}"
    if proc:
        running.append(proc)
        print(f"codex-review: {why}; {GEMINI_MODEL} reviews alone -> {out}", flush=True)
        note = answer_gemini(proc, packet, workdir, out, running,
                             time.monotonic() + args.timeout_min * 60)
    if note:
        fail(f"{why}, and no Gemini review either ({note})")
    print(f"codex-review: {why}: Gemini reviewed alone -> {out}: tell the owner",
          file=sys.stderr, flush=True)
    return 0


def review(args, running):
    try:
        workdir = os.path.realpath(args.cd if args.cd is not None else os.getcwd())
        packet = os.path.abspath(args.packet)
        args.out = os.path.abspath(args.out or packet + ".codex.md")
    except OSError:
        fail("the current folder no longer exists: pass --cd and absolute paths")
    if not os.path.isdir(workdir):
        fail(f"folder does not exist (deleted worktree?): {args.cd}")
    if not os.path.isfile(packet) or os.path.getsize(packet) == 0:
        fail(f"packet file is missing or empty: {args.packet}")
    log_path = args.out + ".log"
    if same_file(args.out, packet) or same_file(log_path, packet):
        fail("--out or its .log would overwrite the packet")

    review_run = not (args.plain or args.write)
    no_codex = ("Codex CLI is not installed" if not shutil.which("codex") else
                "Codex is not signed in: run `codex login`"
                if quick(["codex", "login", "status"], workdir).returncode != 0 else None)
    if no_codex:
        if not review_run:
            fail(no_codex)
        return gemini_alone(packet, workdir, args, running, no_codex)
    r = quick(["git", "-C", workdir, "rev-parse", "--is-inside-work-tree"], workdir)
    git_ok = r.returncode == 0 and r.stdout.strip() == "true"
    if not args.model and not (args.plain or args.write):
        args.model, note = review_model()
        if note:
            print(f"codex-review: {note}", file=sys.stderr, flush=True)
    cmd = build_command(args, workdir, git_ok, read_only_overrides(workdir, write=args.write))

    print(f"codex-review: model={args.model or 'codex default'} effort={args.effort} dir={workdir}"
          f"{'' if git_ok else ' (not a git repo)'} out={args.out}", flush=True)
    gemini = gemini_note = deadline = None
    gemini_out = packet + ".gemini.md"

    def run_gemini():
        nonlocal gemini, gemini_note
        try:
            gemini, gemini_note = start_gemini(packet, workdir, gemini_out)
        except OSError as exc:
            gemini_note = f"cannot start agy: {exc}"
        if gemini:
            running.append(gemini)
            print(f"codex-review: also {GEMINI_MODEL} -> {gemini_out}", flush=True)
        return time.monotonic() + args.timeout_min * 60

    if review_run and args.effort in ("xhigh", "max"):
        deadline = run_gemini()
    def run_codex():
        if os.path.lexists(args.out):
            os.remove(args.out)  # a stale answer must never pass for this run's
        with open(packet, "rb") as stdin, open(log_path, "wb") as log:
            proc = subprocess.Popen(cmd, cwd=workdir, stdin=stdin, stdout=log,
                                    stderr=subprocess.STDOUT, start_new_session=True)
            running.append(proc)
            return watch(proc, log_path, started, args.timeout_min * 60, args.idle_min * 60)

    started = time.monotonic()  # --timeout-min covers the reruns too
    try:
        for run in range(1, BLIND_RUNS + 1):
            code, reason = run_codex()
            if not review_run or reason or code != 0 or not read_nothing(log_path):
                break
            print(f"codex-review: Codex answered without reading the repo (run {run} of {BLIND_RUNS})",
                  file=sys.stderr, flush=True)
    except OSError as exc:
        fail(f"cannot start Codex: {exc}")

    if code < 0:
        code = 128 - code
    blind = review_run and not reason and code == 0 and read_nothing(log_path)
    failed = bool(reason) or code != 0 or blind or not os.path.exists(args.out) \
        or os.path.getsize(args.out) == 0
    if failed and review_run and deadline is None:
        # Codex down (a spent limit, a sign-in): another vendor still reviews, never silently.
        deadline = run_gemini()
    if gemini:
        gemini_note = answer_gemini(gemini, packet, workdir, gemini_out, running, deadline)
    if gemini_note:
        print(f"codex-review: no Gemini review ({gemini_note}): tell the owner",
              file=sys.stderr, flush=True)
    elif gemini:
        print(f"codex-review: Gemini done -> {gemini_out}", flush=True)
    alone = (f"\nOnly Gemini reviewed this -> {gemini_out}: tell the owner"
             if gemini and not gemini_note else "")
    if reason:
        fail(f"stopped: Codex {reason}. Last log lines:\n{tail(log_path)}{alone}", 124)
    if failed:
        what = f"answered {BLIND_RUNS} times without reading the repo" if blind else f"exited with {code} and no answer"
        fail(f"Codex {what}. Last log lines:\n{tail(log_path)}{alone}", code or 1)
    if read_nothing(log_path):
        print("codex-review: Codex read nothing (no command, no tool): if the packet needed the "
              "repo, the answer may be a quiet refusal", file=sys.stderr, flush=True)
    print(f"codex-review: done -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
