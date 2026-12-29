import unittest

from container import engine, image


class RuntimeCheck(unittest.TestCase):
    def test_reports_success(self):
        self.assertIn("Congratulations!", engine("run", "--rm", "--pull=never", image(__file__)))
