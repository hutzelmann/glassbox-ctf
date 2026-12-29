"""Prove the documented solution (solution.md): the payloads reach their goals,
the documented fix stops them, and normal use still works after it.

Spoilers: the payloads, the flags and the fix are exactly the ones documented
in solution.md.
"""
import unittest

from solution import Solution


# solution.md, "The fix": a prepared statement instead of interpolation.
FIX = """<?php
$user = $_POST["username"];
$pass = $_POST["password"];

$stmt = $db->prepare("SELECT * FROM `users` WHERE username = ? AND password = ?");
$stmt->bind_param("ss", $user, $pass);
$stmt->execute();
$result = $stmt->get_result();
?>
"""

# solution.md, "Walkthrough": the payloads, each with its documented goal.
PAYLOADS = {
    "admin' -- -": {"username": "admin' -- -", "password": "x"},
    "UNION password": {"username": "x' UNION SELECT 1, password, 3 FROM users -- -",
                       "password": "x"},
    "UNION hidden": {"username": "x' UNION SELECT 1, text, 3 FROM hidden -- -",
                     "password": "x"},
}


class SqliLoginSolution(Solution, unittest.TestCase):
    def test_documented_solution(self):
        with self.subTest("the documented attack reaches its documented goal"):
            bypassed = self.shows("Welcome, admin!", "", PAYLOADS["admin' -- -"])
            self.assertIn("You are logged in to the admin area.", bypassed)
            self.shows("Welcome, C0n9ratu1ation5!", "", PAYLOADS["UNION password"])
            self.shows("Welcome, 5uper5ecret!", "", PAYLOADS["UNION hidden"])
        with self.subTest("the documented fix stops the same attack"):
            self.save_fix(FIX)
            for name, form in PAYLOADS.items():
                with self.subTest(payload=name):
                    def stopped(form=form):
                        return "your login data is wrong" in self.page("", form)
                    self.until(stopped, f"the fix does not stop the {name} payload")
        with self.subTest("normal use still works after the fix"):
            self.shows("Welcome, test!", "", {"username": "test", "password": "123456"})
            self.shows("your login data is wrong", "", {"username": "test", "password": "wrong"})
