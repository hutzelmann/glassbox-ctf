#!/usr/bin/env python3
"""Run the tests on images already built: all of them, or those of the named challenges."""
import argparse
import importlib.util
import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True   # leave no __pycache__ in the challenge folders
TESTS = Path(__file__).resolve().parent
ROOT = TESTS.parent


class Result(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.passed = set()

    def addSuccess(self, test):
        super().addSuccess(test)
        self.passed.add(type(test).__module__)


def load(file):
    """Import by path: the folder names contain hyphens, so unittest cannot find them."""
    name = str(file.relative_to(ROOT).with_suffix(""))
    spec = importlib.util.spec_from_file_location(name, file)
    module = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("challenge", nargs="*", help="folder name of a challenge")
    parser.add_argument("-v", "--verbose", action="store_true")
    args = parser.parse_args()

    folders = sorted(file.parent for file in ROOT.glob("challenges/*/*/Dockerfile"))
    unknown = set(args.challenge) - {folder.name for folder in folders}
    if unknown:
        parser.error(f"no such challenge: {', '.join(sorted(unknown))}")
    files = [] if args.challenge else sorted(TESTS.glob("test_*.py"))
    problems = []
    for folder in folders:
        if args.challenge and folder.name not in args.challenge:
            continue
        files += sorted(folder.glob("test_*.py"))
        if not (folder / "test_pages.py").exists():
            problems.append(f"{folder.relative_to(ROOT)} has no test_pages.py")
        # A critical snippet means solution.md documents an attack (for hello,
        # a flag to find), so its documented solution needs a test.
        critical = any(file for file in folder.glob("critical.*") if ".orig." not in file.name)
        if critical and not (folder / "test_solution.py").exists():
            problems.append(f"{folder.relative_to(ROOT)} has no test_solution.py")

    modules = [load(file) for file in files]
    suite = unittest.TestSuite(map(unittest.defaultTestLoader.loadTestsFromModule, modules))
    result = unittest.TextTestRunner(resultclass=Result, verbosity=1 + args.verbose).run(suite)
    if result.wasSuccessful():
        problems += [f"{module.__name__}.py ran no test" for module in modules
                     if module.__name__ not in result.passed]
    for problem in problems:
        print(f"FAIL: {problem}", file=sys.stderr)
    return 0 if result.wasSuccessful() and not problems else 1


if __name__ == "__main__":
    sys.exit(main())
