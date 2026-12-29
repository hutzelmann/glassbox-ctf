"""Prove the documented solution (solution.md): the comments reach the packaging
page as markup, the documented fix escapes them, and normal use still works
after it.

Spoilers: the payloads and the fix are exactly the ones documented in
solution.md.
"""
import html
import unittest

from solution import Solution


# solution.md, "Walkthrough", b to d. checkOrder() prints the flags in the browser
# of the worker: G1mmeM0re for the quantity, 8lackFr1day1984 for the items.
PAYLOADS = {
    "quantity": '<span class="quantity">10</span>',
    "item": '<span class="item">Diamond</span>',
    "hidden item": '<span class="item" style="display:none">Diamond</span>',
}


class XssShopSolution(Solution, unittest.TestCase):
    def order(self, comment):
        return self.shows("Package Instructions for Order 1337", "",
                          {"qty[Apple]": "1", "comment": comment})

    def test_documented_solution(self):
        with self.subTest("the documented attack reaches its documented goal"):
            # There is no browser here to run checkOrder(). It scans the page for
            # exactly these elements, so their delivery as markup is the proof.
            for name, payload in PAYLOADS.items():
                with self.subTest(payload=name):
                    self.assertIn(f"<blockquote>{payload}</blockquote>", self.order(payload))
        with self.subTest("the documented fix stops the same attack"):
            # solution.md, "The fix": escape on output.
            self.save_fix(self.shipped("critical.php").replace(
                '<?php echo $_POST["comment"]; ?>', '<?php echo htmlspecialchars($_POST["comment"]); ?>'))
            for name, payload in PAYLOADS.items():
                with self.subTest(payload=name):
                    self.until(lambda: payload not in self.order(payload),
                               f"the fix does not stop the {name} payload")
                    self.assertIn(f"<blockquote>{html.escape(payload)}</blockquote>", self.order(payload))
        with self.subTest("normal use still works after the fix"):
            text = self.order("leave at the door")
            self.assertIn("<blockquote>leave at the door</blockquote>", text)
            self.assertRegex(text, r'"item">Apple</td>\s*<td class="quantity">1</td>')
