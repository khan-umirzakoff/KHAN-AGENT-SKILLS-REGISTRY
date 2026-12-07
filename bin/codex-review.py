#!/usr/bin/env python3
"""Run a read-only Codex review from a packet file without the known hangs.

Usage: codex-review PACKET [--effort high] [--cd DIR] [--out FILE] [--model M]
                           [--timeout-min 45] [--idle-min 15]

What it fixes (seen in past sessions):
- `codex exec` waits on stdin forever when the prompt is an argument and stdin stays open:
  the packet is always fed from its file.
- Codex refuses to start outside a git repo or in a deleted worktree: checked up front.
- A stalled run sits silent for hours: its whole process group is stopped after --idle-min
  without output or --timeout-min in total, and when the wrapper itself is cancelled.
- The reviewer inherited every MCP server, ChatGPT app (Gmail, Drive...) and plugin, and
  `-c mcp_servers={}` does not remove them: the user config is skipped and those tool
  sources are switched off, so the reviewer only reads files and searches the web.
Exit codes: 0 done, 2 bad input or setup, 124 stopped by a time limit, 128+N killed by
signal N, else Codex's own. Run it as a background command and wait for it to finish;
the answer lands in --out.
"""
import argparse
import math
import os
import shutil
import signal
import subprocess
import sys
import time

EFFORTS = ("low", "medium", "high", "xhigh")
# Tool sources a reviewer must not have; only the ones this Codex version knows are passed.
TOOL_FEATURES = ("apps", "plugins", "remote_plugin", "computer_use", "browser_use",
                 "browser_use_external", "hooks", "memories")
CHECK_TIMEOUT_S = 60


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


def features_to_disable(cwd):
    r = quick(["codex", "features", "list"], cwd)
    if r.returncode != 0:
        fail(f"could not read Codex features: {r.stderr.strip()[:300]}")
    known = {line.split()[0] for line in r.stdout.splitlines() if line.strip()}
    return [f for f in TOOL_FEATURES if f in known]


def build_command(args, workdir, git_ok, disabled):
    cmd = ["codex", "exec", "--ignore-user-config", "--sandbox", "read-only", "--ephemeral",
           "--color", "never", "-c", "approval_policy=never",
           "-c", f"model_reasoning_effort={args.effort}", "-C", workdir, "-o", args.out]
    for feature in disabled:
        cmd += ["--disable", feature]
    if args.model:
        cmd += ["-m", args.model]
    if not git_ok:
        cmd.append("--skip-git-repo-check")
    cmd.append("-")  # prompt comes from stdin, which is the packet file
    return cmd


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


def watch(proc, log_path, timeout_s, idle_s, poll_s=5.0):
    """Wait for proc; stop its group on total or idle timeout. Returns (code, reason)."""
    start = last_change = time.monotonic()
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
    p = argparse.ArgumentParser(prog="codex-review", description=__doc__.split("\n")[0])
    p.add_argument("packet", help="file with the review request (never stdin)")
    p.add_argument("--effort", default="high", choices=EFFORTS)
    p.add_argument("--cd", help="folder Codex reads (default: current)")
    p.add_argument("--out", help="answer file (default: <packet>.codex.md)")
    p.add_argument("--model", help="leave empty for the newest default model")
    p.add_argument("--timeout-min", type=positive_minutes, default=45)
    p.add_argument("--idle-min", type=positive_minutes, default=15)
    args = p.parse_args(argv)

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

    if not shutil.which("codex"):
        fail("Codex CLI is not installed")
    if quick(["codex", "login", "status"], workdir).returncode != 0:
        fail("Codex is not signed in: run `codex login`")
    r = quick(["git", "-C", workdir, "rev-parse", "--is-inside-work-tree"], workdir)
    git_ok = r.returncode == 0 and r.stdout.strip() == "true"
    cmd = build_command(args, workdir, git_ok, features_to_disable(workdir))

    print(f"codex-review: effort={args.effort} dir={workdir}"
          f"{'' if git_ok else ' (not a git repo)'} out={args.out}", flush=True)
    try:
        if os.path.lexists(args.out):
            os.remove(args.out)  # a stale answer must never pass for this run's
        with open(packet, "rb") as stdin, open(log_path, "wb") as log:
            proc = subprocess.Popen(cmd, cwd=workdir, stdin=stdin, stdout=log,
                                    stderr=subprocess.STDOUT, start_new_session=True)
            running.append(proc)
            code, reason = watch(proc, log_path, args.timeout_min * 60, args.idle_min * 60)
    except OSError as exc:
        fail(f"cannot start Codex: {exc}")

    if reason:
        fail(f"stopped: Codex {reason}. Last log lines:\n{tail(log_path)}", 124)
    if code < 0:
        code = 128 - code
    if code != 0 or not os.path.exists(args.out) or os.path.getsize(args.out) == 0:
        fail(f"Codex exited with {code} and no answer. Last log lines:\n{tail(log_path)}",
             code or 1)
    print(f"codex-review: done -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
