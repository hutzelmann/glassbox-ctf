import html
import re
import unittest

from pages import WebChallenge


class XssCookie(WebChallenge, unittest.TestCase):
    pages = {"index.php": "XSS Cookie Challenge", "search.php": "Search for Content",
             "chat.php": "Chat with the Admin", "log.php": "Web Analytics"}

    def test_search_and_login(self):
        for level in 0, 1, 2:
            with self.subTest(level=level):
                self.shows("the search for <i>apples</i> returned no results", "search.php?q=apples", level=level)
                self.shows("Guest User Access", "search.php", level=level)
                self.shows("Hello Alice", "search.php", {"action": "login"}, level)
                self.shows("Guest User Access", "search.php", {"action": "logout"}, level)

    def test_log(self):
        self.page("log.php?visit=1")
        self.shows("<summary>", "log.php")
        self.assertIn("?visit=1", self.page("log.php"))
        self.assertNotIn("?visit=1", self.page("log.php?action=clear"))

    def test_admin_opens_a_link(self):
        """The admin is a real browser, so this also proves that the editor bundles run."""
        for level, link, editors in ((0, "search.php?q=apples", 0), (1, "search.php?q=apples", 0),
                                     (2, "fix.php", 1), (2, "search.php?debug=2", 2)):
            with self.subTest(link=link, level=level):
                form = {"link": "http://localhost/" + link}
                text = self.shows("the page seems fine to me", "chat.php", form, level)
                if level >= 1:
                    errors, _, seen = text.partition("Page Seen by Admin")
                    self.assertIn("JavaScript Errors in Admin", errors)
                    # Chromium asks for an icon that no challenge has.
                    self.assertEqual([line for line in re.findall(r"\[[A-Z]+\] .*", errors)
                                      if "/favicon.ico" not in line], [])
                    self.assertEqual(html.unescape(seen).count('class="cm-editor'), editors)
