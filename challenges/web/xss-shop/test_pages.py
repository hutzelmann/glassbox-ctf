import unittest

from pages import WebChallenge


class XssShop(WebChallenge, unittest.TestCase):
    pages = {"index.php": "Shopping Cart"}

    def test_order(self):
        nothing = {"qty[Apple]": "", "qty[Banana]": "", "qty[Cherry]": "", "comment": ""}
        for level in 0, 1, 2:
            with self.subTest(level=level):
                order = {**nothing, "qty[Apple]": "2", "comment": "Gift wrap"}
                text = self.shows("<blockquote>Gift wrap</blockquote>", "", order, level)
                self.assertRegex(text, r'"item">Apple</td>\s*<td class="quantity">2</td>')
                self.shows("No comment provided.", "", {**order, "comment": ""}, level)
                self.shows("no items selected", "", nothing, level)
