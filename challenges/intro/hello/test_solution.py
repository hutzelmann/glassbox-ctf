"""Prove the documented solution (solution.md): the first flag is delivered in
the page source, although the browser does not render it.

Spoilers: the flag is the one documented in solution.md.
"""
import unittest

from solution import Solution


class HelloSolution(Solution, unittest.TestCase):
    # solution.md documents no code bug, so there is no attack and no fix to test.
    def test_documented_solution(self):
        with self.subTest("the documented flag is delivered as an HTML comment"):
            self.shows("Your first flag is: <!-- H3ll0W0rld -->", "")
