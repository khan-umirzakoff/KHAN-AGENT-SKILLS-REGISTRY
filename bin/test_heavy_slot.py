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

    def hold(self, seconds):
        """Start a run that holds the only slot, and wait until it does."""
        started = os.path.join(self.tmp, "started")
        proc = self.run_in_slot("sh", "-c", f"touch {started}; sleep {seconds}")
        self.addCleanup(lambda: proc.poll() is None and proc.kill())
        for _ in range(100):
            if os.path.exists(started):
                return proc
            time.sleep(0.05)
        self.fail("the first run never got the slot")

    def test_second_run_waits_until_the_slot_is_free(self):
        first = self.hold(1.5)
        mark = os.path.join(self.tmp, "second")
        second = self.run_in_slot("sh", "-c", f"touch {mark}")
        time.sleep(0.8)
        self.assertFalse(os.path.exists(mark))  # still waiting while the first runs
        err = second.communicate(timeout=10)[1]
        self.assertEqual((first.wait(5), second.returncode), (0, 0))
        self.assertIn("all 1 slot(s) busy", err)
        self.assertIn("sleep 1.5", err)  # says who it waits for

    def test_a_killed_holder_frees_its_slot(self):
        first = self.hold(5)
        first.send_signal(signal.SIGKILL)  # the wrapper dies; the kernel drops its lock
        first.wait(5)
        t = time.monotonic()
        self.assertEqual(self.run_in_slot("true").wait(10), 0)
        self.assertLess(time.monotonic() - t, 3)

    def test_nested_run_starts_at_once_and_exit_codes_pass_through(self):
        self.hold(5)
        nested = self.run_in_slot("sh", "-c", "exit 3", HEAVY_HELD="1")
        self.assertEqual(nested.wait(3), 3)
        timed_out = self.run_in_slot("sh", "-c", f"touch {self.tmp}/ran", HEAVY_TIMEOUT="0.5")
        err = timed_out.communicate(timeout=10)[1]
        self.assertEqual(timed_out.returncode, 75, err)
        self.assertIn("gave up waiting", err)
        self.assertFalse(os.path.exists(f"{self.tmp}/ran"))

    def test_slots_follow_ram(self):
        gib = 2**30
        # a Linux kernel reports less than the nominal size
        cases = {8: 1, 15.4: 1, 16: 1, 31.3: 2, 64: 4, 62.6: 4}
        self.assertEqual({k: heavy.slots_for(k * gib) for k in cases}, cases)


if __name__ == "__main__":
    unittest.main()
