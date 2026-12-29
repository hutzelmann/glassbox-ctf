import unittest

from pages import WebChallenge


class SqliBlind(WebChallenge, unittest.TestCase):
    pages = {"index.php": "Admin Login"}

    def test_login(self):
        for level in 0, 1, 2:
            with self.subTest(level=level):
                right = self.shows("You are logged in to the admin area.", "", {"username": "test", "password": "123456"}, level)
                self.shows("your login data is wrong", "", {"username": "test", "password": "wrong"}, level)
                self.shows("not provided complete login", "", {"username": "test", "password": ""}, level)
        self.assertIn("<td>123456</td>", right)   # level 2 lists the returned row

    def test_query_runtime(self):
        self.shows("Query runtime:", "", {"username": "test", "password": "123456"}, level=1)
