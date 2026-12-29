## Why

The tests added with the page checks prove that every challenge still works as a
normal visitor uses it. Whether a challenge can still be *solved* is checked by
hand in a browser. After an update such as PHP 8.5 to 8.6, nobody notices if the
documented attack no longer reaches its goal, or if the documented fix no longer
stops it: the flags, payloads and fixes all live in `solution.md`, which no test
reads.

## What Changes

- Add `test_solution.py` to every challenge whose `solution.md` documents an
  attack: the SQLi ladder, the XSS ladder and both binary rungs. Each file
  proves three things on a container the test itself starts:
  1. the documented attack reaches its documented goal on the shipped code,
  2. the documented fix, saved through the Fix editor, makes the same attack
     fail,
  3. normal use still works after the fix.
- `hello` gets a `test_solution.py` that checks only its documented first flag
  (delivered inside an HTML comment). `runtime-check` gets nothing, its
  solution documents no attack and no flag.
- The runner fails a challenge that documents an attack but ships no
  `test_solution.py`: a challenge folder with a `critical.<ext>` snippet and no
  `test_solution.py` fails the run, the same way a missing `test_pages.py`
  fails it today.
- Add what the solution tests share in `tests/`: a `Solution` base class (Fix
  editor Save, waiting out the opcache delay with a deadline) and a small ELF
  reader that reads symbol, string and gadget addresses from the built binary
  instead of hard-coding them. Python standard library only, and `tests/` names
  no challenge, as before.
- Correct `AGENTS.md`, `tests/README.md` and `openspec/config.yaml`, which all
  say that solving is checked by hand.

The tests use only the payloads, fixes and flags that `solution.md` already
documents, and only against containers the tests start themselves on
127.0.0.1. `test_pages.py` stays free of attacks, flags and fixes.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `build-and-publish`: one added requirement.

## Impact

- Tests and documentation only. No challenge, no page, no image content
  changes: the challenge Dockerfiles already copy named files, so no
  `test_solution.py` can end up in an image, and the existing page tests
  already assert that none does.
- A new challenge must now ship a `test_solution.py` in addition to
  `test_pages.py`, or the check on pull requests fails.
- Not covered, on purpose: the Professional tools sections of the solutions
  (`sqlmap`, Burp Suite, pwntools and friends) need tools the images do not
  ship; the multi-row enumeration loop of the blind rung (dozens of requests
  per character) and the deliberate `SLEEP` denial of service on the login
  rung, which `solution.md` itself says to keep off shared machines; and
  JavaScript execution in the test's own client, which the runner does not
  have. Where a goal is only observable in a browser, the test proves the
  delivered markup that the solution itself uses as proof (its curl checks),
  and the one challenge that ships a real browser, the cookie theft, is driven
  end to end through that in-container browser.
