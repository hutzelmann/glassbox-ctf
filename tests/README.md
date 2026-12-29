# Tests

`tests/run.sh` builds every image and runs all tests (`ENGINE=docker` for docker). On
images already built:

```sh
python3 tests/run.py -v             # all tests
python3 tests/run.py -v <name>      # one challenge, by its folder name
```

What belongs to one challenge lives in the folder of that challenge. Here is only what
they share:

- `run.py` finds and runs `tests/test_*.py` and `challenges/*/*/test_*.py`. A challenge
  without `test_pages.py`, one whose folder ships a `critical.<ext>` without
  `test_solution.py`, or a test file in which no test ran, fails.
- `container.py` starts the container of a challenge and removes it afterwards.
- `apache.conf` is mounted into that container, so that PHP messages also reach its log.
- `pages.py` holds the page checks that all challenges share, and the page helpers
  their solution tests build on.
- `solution.py` holds the basis of every `test_solution.py`: saving the documented fix
  through the Fix editor, and waiting out the opcache with a deadline.
- `elf.py` reads symbol, string and gadget addresses out of a built binary, so the
  tests of the native family never hard-code one.
- `test_platform.py` checks the platform itself.

## The page tests of a challenge

`test_pages.py` uses the challenge with normal input, no exploits, flags or fixes. `pages`
names every page with a text it must show; the shared checks then load each page at every
debug level, save and restore in the Fix editor, and lint. Add what is special:

```python
import unittest

from pages import WebChallenge              # NativeChallenge for the C family


class Example(WebChallenge, unittest.TestCase):
    pages = {"index.php": "Example"}

    def test_search(self):
        self.shows("no results", "?q=apples", level=1)
```

## The solution tests of a challenge

Every challenge whose `solution.md` documents an attack also has a `test_solution.py`.
It holds the payloads, flags and fixes that `solution.md` documents, and nothing else:
no invented variants, and no attack against anything but the container the test starts
itself. One test method walks the three phases in order:

```python
import unittest

from solution import Solution              # NativeSolution for the C family


class ExampleSolution(Solution, unittest.TestCase):
    def test_documented_solution(self):
        with self.subTest("the documented attack reaches its documented goal"):
            ...   # the documented payload in, its documented goal in the response
        with self.subTest("the documented fix stops the same attack"):
            self.save_fix(FIX)   # the fix from solution.md, through the Fix editor
            self.until(probe, "the fix does not stop the payload")
        with self.subTest("normal use still works after the fix"):
            ...   # an ordinary visitor's flow, on the fixed challenge
```

`save_fix` posts the fix exactly as a learner's Save does, with the editor's extra
fields, and then reads the editor back. `until` polls a probe with a deadline, because
after a Save PHP can run the old code for up to 2 more seconds (opcache). The binary
rungs read their payload's addresses from the built binary with `elf.py`, the way the
solution reads them with `nm` or `objdump`, so no address is hard-coded.

## A further test file

Any other `test_<name>.py` in the folder of a challenge is found by itself. Each class gets
its own fresh container of that challenge, on a free port:

```python
import unittest

from container import Challenge, engine


class ExampleAnswers(Challenge, unittest.TestCase):
    def test_page(self):
        print(self.base)                        # address, "http://127.0.0.1:<port>/"
        self.fetch("index.php")                 # GET, returns bytes, fails unless 200
        self.fetch("index.php", {"a": "b"})     # POST; cookies last for one test method
        engine("exec", self.container, "id")    # a command inside the container
```

The container is shared by the methods of a class, so undo what would disturb another one.
After a Save in the Fix editor, PHP can run the old code for up to 2 more seconds (opcache).
Test files must not get into the image: name the files in the `COPY` lines of the
Dockerfile so that `test_*.py` does not match.
