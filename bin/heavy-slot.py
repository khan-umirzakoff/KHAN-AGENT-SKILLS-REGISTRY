#!/usr/bin/env python3
"""Run a heavy command (a full test suite, smoke, a release gate) in a machine-wide slot.

Usage: heavy-slot [--timeout SECONDS] -- COMMAND [ARGS...]

Every checkout, project and agent on the machine shares the slots, so heavy runs take turns
instead of failing each other's timing tests (a release gate failed twice under load, 2026-12-20).
Slots: one per 16 GB of RAM, at least one (HEAVY_SLOTS overrides), so on a 16 GB laptop a release
gate runs alone and a 64 GB machine runs four at once. A slot is a kernel flock: a holder that
dies, kill -9 included, frees it. A heavy-slot inside a heavy run starts at once (HEAVY_HELD).
The wait gives up after HEAVY_TIMEOUT seconds (default 90 min) with exit 75, the command unrun.
Same interface as mokevnin/heavy, which can replace this once it has a track record.
Exit: the command's own; 128+N when signal N ended it; 127 when it does not exist.
"""
import json
import os
import random
import shutil
import signal
import stat
import subprocess
import sys
import time

try:
    import fcntl
except ImportError:
    fcntl = None  # Windows

DIR = os.environ.get("HEAVY_DIR") or f"/tmp/heavy-slot-{os.getuid() if fcntl else 0}"


def slots_for(ram_bytes):
    """One slot per 16 GB; the 2 GiB covers what a Linux kernel keeps out of the total."""
    return max(1, int((ram_bytes / 2**30 + 2) // 16))


def holder(i):
    try:
        with open(os.path.join(DIR, f"slot-{i}.holder")) as fh:
            h = json.load(fh)
        return f"pid {h['pid']} for {time.time() - h['started']:.0f}s: {h['command']} in {h['cwd']}"
    except (OSError, ValueError, KeyError):
        return "unknown"


def acquire(command, timeout):
    """Returns the open file that holds a slot's lock until this process exits."""
    ram = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES")
    slots = max(1, int(os.environ.get("HEAVY_SLOTS") or slots_for(ram)))
    os.makedirs(DIR, mode=0o700, exist_ok=True)
    # a shared /tmp: only a folder of our own keeps other users from planting links or reading commands
    st = os.lstat(DIR)
    if not stat.S_ISDIR(st.st_mode) or st.st_uid != os.getuid():
        print(f"heavy-slot: {DIR} must be a folder of your own, not a link", file=sys.stderr)
        sys.exit(2)
    if st.st_mode & 0o077:
        os.chmod(DIR, 0o700)  # made open by umask or an older heavy-slot
    start, said = time.monotonic(), False
    while True:
        for i in range(slots):
            fh = open(os.path.join(DIR, f"slot-{i}.lock"), "a")
            try:
                fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                fh.close()
                continue
            with open(os.path.join(DIR, f"slot-{i}.holder"), "w") as out:
                json.dump({"pid": os.getpid(), "started": time.time(), "command": command,
                           "cwd": os.getcwd()}, out)
            if said:
                print(f"heavy-slot: got slot {i} after {time.monotonic() - start:.0f}s",
                      file=sys.stderr, flush=True)
            return fh
        if not said:
            print(f"heavy-slot: all {slots} slot(s) busy, waiting:",
                  *(f"  slot {i}: {holder(i)}" for i in range(slots)),
                  sep="\n", file=sys.stderr, flush=True)
            said = True
        if time.monotonic() - start > timeout:
            print(f"heavy-slot: gave up waiting after {timeout:.0f}s; {command} did not run",
                  file=sys.stderr)
            sys.exit(75)
        time.sleep(0.25 + random.random() / 10)


def main():
    args = sys.argv[1:]
    timeout = float(os.environ.get("HEAVY_TIMEOUT") or 90 * 60)
    if args[:1] == ["--timeout"]:
        timeout, args = float(args[1]), args[2:]
    if args[:1] == ["--"]:
        args = args[1:]
    if not args:
        sys.exit(__doc__)
    if fcntl is None:
        # shortcut: no slots on Windows, the command just runs; add msvcrt locks when two heavy runs meet there.
        sys.exit(subprocess.call([shutil.which(args[0]) or args[0], *args[1:]]))
    # kept open until exit: closing it would free the slot
    _slot = None if os.environ.get("HEAVY_HELD") else acquire(" ".join(args), timeout)
    try:
        child = subprocess.Popen(args, env={**os.environ, "HEAVY_HELD": "1"})
    except FileNotFoundError:
        print(f"heavy-slot: {args[0]}: command not found", file=sys.stderr)
        sys.exit(127)
    for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, lambda n, _frame: child.send_signal(n))
    code = child.wait()
    sys.exit(128 - code if code < 0 else code)


if __name__ == "__main__":
    main()
