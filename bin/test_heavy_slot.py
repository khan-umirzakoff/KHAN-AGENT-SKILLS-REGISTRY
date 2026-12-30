"""Self-check for heavy-slot.py. Run: python3 bin/test_heavy_slot.py"""
import importlib.util
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "heavy-slot.py")
spec = importlib.util.spec_from_file_location("heavy_slot", TOOL)
heavy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(heavy)


class HeavySlotTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        env = {k: v for k, v in os.environ.items() if not k.startswith("HEAVY_")}
        self.env = dict(env, HEAVY_DIR=os.path.join(self.tmp, "slots"), HEAVY_SLOTS="1")

    def run_in_slot(self, *cmd, **env):
        return subprocess.Popen([sys.executable, TOOL, "--", *cmd], env=dict(self.env, **env),
                                stderr=subprocess.PIPE, text=True)

    def hold(self):
        """Start a run that holds the only slot until self.release, and wait until it does."""
        started, self.release = (os.path.join(self.tmp, n) for n in ("started", "release"))
        # also ends once setUp's folder is gone, so no orphaned holder outlives the test
        loop = f"while [ -d {self.tmp} ] && [ ! -e {self.release} ]; do sleep 0.05; done"
        proc = self.run_in_slot("sh", "-c", f"touch {started}; {loop}")
        self.addCleanup(lambda: open(self.release, "w").close())  # ends an orphaned holder too
        for _ in range(100):
            if os.path.exists(started):
                return proc
            time.sleep(0.05)
        self.fail("the first run never got the slot")

    def test_second_run_waits_until_the_slot_is_free(self):
        first = self.hold()
        mark = os.path.join(self.tmp, "second")
        second = self.run_in_slot("sh", "-c", f"touch {mark}")
        time.sleep(1)
        self.assertFalse(os.path.exists(mark))  # still waiting while the first runs
        open(self.release, "w").close()
        err = second.communicate(timeout=10)[1]
        self.assertEqual((first.wait(5), second.returncode), (0, 0))
        self.assertIn("all 1 slot(s) busy", err)
        self.assertIn("touch " + os.path.join(self.tmp, "started"), err)  # says who it waits for

    def test_a_killed_holder_frees_its_slot(self):
        first = self.hold()
        first.send_signal(signal.SIGKILL)  # the wrapper dies; the kernel drops its lock
        first.wait(5)
        t = time.monotonic()
        self.assertEqual(self.run_in_slot("true").wait(10), 0)
        self.assertLess(time.monotonic() - t, 3)

    def test_nested_run_starts_at_once_and_exit_codes_pass_through(self):
        self.hold()
        nested = self.run_in_slot("sh", "-c", "exit 3", HEAVY_HELD="1")
        self.assertEqual(nested.wait(3), 3)
        timed_out = self.run_in_slot("sh", "-c", f"touch {self.tmp}/ran", HEAVY_TIMEOUT="0.5")
        err = timed_out.communicate(timeout=10)[1]
        self.assertEqual(timed_out.returncode, 75, err)
        self.assertIn("gave up waiting", err)
        self.assertFalse(os.path.exists(f"{self.tmp}/ran"))

    def test_lock_folder_is_closed_to_others_and_never_a_link(self):
        os.makedirs(self.env["HEAVY_DIR"])
        os.chmod(self.env["HEAVY_DIR"], 0o755)
        self.assertEqual(self.run_in_slot("true").wait(5), 0)
        self.assertEqual(os.stat(self.env["HEAVY_DIR"]).st_mode & 0o777, 0o700)
        link = os.path.join(self.tmp, "link")
        os.symlink(self.env["HEAVY_DIR"], link)
        proc = self.run_in_slot("true", HEAVY_DIR=link)
        self.assertEqual(proc.wait(5), 2)
        self.assertIn("not a link", proc.stderr.read())

    def test_slots_follow_ram(self):
        gib = 2**30
        # a Linux kernel reports less than the nominal size
        cases = {8: 1, 15.4: 1, 16: 1, 31.3: 2, 64: 4, 62.6: 4}
        self.assertEqual({k: heavy.slots_for(k * gib) for k in cases}, cases)

    def test_windows_runs_the_command_without_a_slot(self):
        # as Python there: no fcntl module, no getuid or sysconf
        as_windows = ("import os, runpy, sys; sys.modules['fcntl'] = None; del os.getuid, os.sysconf; "
                      f"sys.argv = ['heavy-slot', '--', 'sh', '-c', 'exit 3']; runpy.run_path({TOOL!r}, run_name='__main__')")
        self.assertEqual(subprocess.run([sys.executable, "-c", as_windows], env=self.env).returncode, 3)


if __name__ == "__main__":
    unittest.main()
