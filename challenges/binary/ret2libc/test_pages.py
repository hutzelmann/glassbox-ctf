import unittest

from pages import NativeChallenge


class Ret2libc(NativeChallenge, unittest.TestCase):
    pages = {"index.php": "Download the"}
