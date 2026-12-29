import unittest

from pages import WebChallenge


class SqliInsert(WebChallenge, unittest.TestCase):
    pages = {"index.php": "User Registration"}

    def test_register_and_login(self):
        for level in 0, 1, 2:
            with self.subTest(level=level):
                user = f"visitor{level}"
                register = {"reg_username": user, "reg_password": "secret", "register_submit": "Register"}
                login = {"username": user, "password": "secret", "login_submit": "Login"}
                self.shows("Registration successful.", "", register, level)
                self.shows(f"Welcome, {user}!", "", level=level)   # the session
                self.shows("Register a new account", "", {"logout": "1"}, level)
                self.shows(f"Welcome, {user}!", "", login, level)
                self.page("", {"logout": "1"}, level)
                self.shows("Invalid username or password.", "", {**login, "password": "wrong"}, level)
                self.shows("already taken", "", register, level)
        self.shows("<td>visitor2</td>", "", level=2)
        self.assertNotIn("visitor2", self.page("?action=reset", level=2))
