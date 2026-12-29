import unittest

from pages import NativeChallenge


class Ret2win(NativeChallenge, unittest.TestCase):
    pages = {"index.php": "Download the"}
