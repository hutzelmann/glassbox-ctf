import unittest

from pages import WebChallenge


class XssLight(WebChallenge, unittest.TestCase):
    pages = {"index.php": "Search for Content"}

    def test_search(self):
        for level in 0, 1, 2:
            with self.subTest(level=level):
                self.shows("the search for <i>apples</i> returned no results", "?q=apples", level=level)
