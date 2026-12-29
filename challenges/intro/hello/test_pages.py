import unittest

from pages import WebChallenge


class Hello(WebChallenge, unittest.TestCase):
    pages = {"index.php": "Hello Hacker"}

    def test_visit(self):
        self.shows("Your first flag is", "")
        self.shows("<td>REQUEST_METHOD</td>", "", level=2)
