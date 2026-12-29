"""Prove the documented solution (solution.md): the payload is reflected as
markup, the documented fix escapes it, and normal use still works after it.

Spoilers: the payload, the flag and the fix are exactly the ones documented
in solution.md.
"""
import html
import unittest
import urllib.parse
import urllib.request

from solution import Solution


# solution.md, "Walkthrough", c.
PAYLOAD = "<script>alert(document.cookie)</script>"
SEARCH = "?q=" + urllib.parse.quote(PAYLOAD)


class XssLightSolution(Solution, unittest.TestCase):
    def test_documented_solution(self):
        with self.subTest("the documented attack reaches its documented goal"):
            # The alert itself needs a browser. The markup as delivered, and the
            # cookie its script would read, are the documented proof without one.
            with urllib.request.urlopen(self.base + SEARCH, timeout=60) as answer:
                self.assertIn(PAYLOAD, answer.read().decode())
                self.assertIn("session=5uper5ecret5ession5trin9", answer.headers.get("Set-Cookie", ""))
        with self.subTest("the documented fix stops the same attack"):
            # solution.md, "The fix": escape on output.
            self.save_fix(self.shipped("critical.php").replace(
                '<?php echo $_GET["q"];', '<?php echo htmlspecialchars($_GET["q"]);'))
            self.until(lambda: PAYLOAD not in self.page(SEARCH), "the fix does not stop the payload")
            self.shows(f"the search for <i>{html.escape(PAYLOAD)}</i>", SEARCH)
        with self.subTest("normal use still works after the fix"):
            self.shows("the search for <i>apples</i> returned no results", "?q=apples")
