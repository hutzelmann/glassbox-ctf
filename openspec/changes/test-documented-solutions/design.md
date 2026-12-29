# Design

## Shape of one solution test

Every `test_solution.py` holds one class on the shared `Solution` base
(`tests/solution.py`), which extends the page checks' `PageChecks` so the
solution pages get the same guarantees (no PHP message in a page, page not cut
off, no PHP message in the container log at the end of the class). The class
gets one fresh container, like every test class. One test method runs the
three phases in order, as `subTest` blocks:

1. **Attack.** The payload from `solution.md` goes to the page the solution
   names, and the response must show the documented goal (a flag, the admin's
   greeting, the forged row in the debug table, code execution). A challenge
   with several documented payload goals asserts each one.
2. **Fix.** The fix code from `solution.md` is saved through the Fix editor
   (`fix.php`, `Save` button, the same POST a learner's browser sends,
   including the extra editor fields such as `build.flags`). The save must
   report success, and the editor must then hold the fixed code.
3. **After the fix.** The same attack payloads are retried and must now fail,
   and the normal use of the challenge must still work (the page tests keep
   covering normal use before the fix; this phase repeats it afterwards).

## Waiting out the opcache

After a Save, PHP may serve the old `critical.php` for up to 2 more seconds.
Phase 3 therefore does not assert directly after the save; it polls a probe
(the retried attack) until the outcome flips, with a deadline well above the
2 seconds. If the fix never takes effect, the poll fails with a message that
names the payload that kept working, so a broken Fix editor or Save-hook is
caught instead of turning into a hang or a false pass. The native family
rebuilds in the Save itself, so there the first probe already passes.

## What the shared parts are

- `tests/solution.py`, the `Solution` base class (and `NativeSolution` for the
  C family, which sends the `build.flags` field). It extends the `PageChecks`
  half of `pages.py`, which is split off `WebChallenge` so the solution tests
  get the page helpers without inheriting the shared page tests, which keep
  running once per challenge in `test_pages.py`.
- `tests/elf.py`, a reader for the binary rungs: a symbol's address, a
  string's virtual address, and a gadget's address, parsed from the
  downloadable binary with the standard library. The solutions read the same
  facts with `nm`, `objdump` or `ROPgadget`; the tests read them from the same
  artifact, so a build whose addresses moved stays covered and nothing is
  hard-coded.

## Decisions

- **The goal is proven at the level the solution itself proves it.** The
  solutions confirm the reflected and stored XSS with curl: the payload comes
  back as real markup, unescaped, which is the whole weakness; the flags those
  rungs print come from client-side JavaScript, which the runner has no engine
  for. The tests assert exactly that delivered markup. The cookie-theft rung
  ships a real browser in its container, so its test drives the full
  documented chain, link in the chat, admin bot, analytics log, end to end.
- **Blind timing against a measured baseline.** The blind rung's timing
  channel is asserted as the difference between a false guess's measured
  query runtime and a true guess's runtime (the solution documents ~2000 ms
  against a few ms), not against a fixed number, so a slow machine cannot
  fail a working challenge.
- **A challenge that documents an attack is one that ships a
  `critical.<ext>`.** Every vulnerability challenge follows the glass-box
  contract, so the runner requires `test_solution.py` of every challenge
  folder that ships a `critical.<ext>` (the SQLi, XSS and binary ladders, and
  `hello`, whose documented goal is finding the delivered comment). A setup
  container without the contract (`runtime-check`) stays exempt. This names no
  challenge in `tests/` and catches a future challenge the day it is added.
- **Payloads and flags live only in `test_solution.py`.** The page tests stay
  clean of them, and no Dockerfile copies test files, which the page tests
  already assert per challenge.
