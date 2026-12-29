"""Checks of the platform itself, on the image of the PHP family."""
import unittest

from container import PREFIX, Challenge, engine
from pages import LOG_MESSAGE, PAGE_MESSAGE


class PhpMessages(Challenge, unittest.TestCase):
    """Without this, a PHP that hides its messages would make every page check pass."""
    image = f"{PREFIX}-php"

    def test_deprecation_reaches_page_and_log(self):
        code = "<?php trigger_error('canary', E_USER_DEPRECATED);"
        engine("exec", self.container, "sh", "-c", 'echo "$1" > /var/www/html/canary.php', "sh", code)
        self.assertRegex(self.fetch("canary.php").decode(), PAGE_MESSAGE)
        self.assertRegex(engine("logs", self.container), LOG_MESSAGE)
