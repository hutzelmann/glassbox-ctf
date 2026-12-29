"""The basis of every challenge's test_solution.py: prove the documented
solution of that challenge. See README.md in this folder."""
import time

from pages import NativeChallenge, PageChecks


class Solution(PageChecks):
    """Combine with unittest.TestCase in a test_solution.py inside the folder
    of a challenge. The class gets one fresh container; write the documented
    solution's three phases into one test method, in order: the attack reaches
    its documented goal, the documented fix saved through the Fix editor stops
    the same attack, and normal use still works afterwards.
    """

    def save_fix(self, content):
        """Save the documented fix through the Fix editor, as a learner does."""
        form = {"content": content, "save": "Save", **self.fix_fields()}
        self.shows("Saved and rebuilt successfully.", "fix.php", form)
        self.assertEqual(self.editor(), content)

    def until(self, probe, what, timeout=15):
        """Run probe() until it returns true, and fail with `what` if it never
        does. After a Save, PHP can run the old code for up to 2 more seconds
        (opcache), so the effect of a fix may arrive a little late."""
        deadline = time.monotonic() + timeout
        while True:
            if probe():
                return
            if time.monotonic() > deadline:
                self.fail(f"{timeout} s passed: {what}")
            time.sleep(0.25)


class NativeSolution(Solution):
    """The same for the C family: the Fix editor saves critical.c and the
    compiler flags together, and saving recompiles the binary."""

    critical = "critical.c"
    fix_fields = NativeChallenge.fix_fields
