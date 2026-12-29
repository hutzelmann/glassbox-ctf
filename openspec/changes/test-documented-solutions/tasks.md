## 1. Shared parts and rules

- [x] 1.1 Split the page helpers of `pages.py` into `PageChecks` and add
  `tests/solution.py` with the `Solution` and `NativeSolution` bases (Save
  through the Fix editor, poll with a deadline)
- [x] 1.2 Make the runner fail a challenge that ships a `critical.<ext>`
  without `test_solution.py`
- [x] 1.3 Add `tests/elf.py`, the address reader for the binary rungs
- [x] 1.4 Correct `AGENTS.md`, `tests/README.md` and `openspec/config.yaml`

## 2. The challenges

- [x] 2.1 `sqli-login`: the reference, shown working before the rest
- [x] 2.2 `sqli-blind`: boolean and LIKE channels, timing against a measured
  baseline, the hidden table
- [x] 2.3 `sqli-insert`: the two-row break-out that exfiltrates the stored
  secret, and the forged account with a self-chosen hash
- [x] 2.4 `xss-light`: the reflected script, the session cookie it reads
- [x] 2.5 `xss-shop`: the forged `.quantity` and `.item` elements on the
  packaging page
- [x] 2.6 `xss-cookie`: login with a handed-out cookie, the admin bot chain
  through chat, exfiltration into the analytics log
- [x] 2.7 `ret2win`: payload with `win()`'s address read from the binary
- [x] 2.8 `ret2libc`: the documented ROP chain with addresses read from the
  binary, flag out of the shell
- [x] 2.9 `hello`: the documented first flag

## 3. Verify

- [ ] 3.1 Each challenge's solution test passes on an image built from this
  checkout, one challenge at a time (all but sqli-insert pass; its failure is
  the defect in its documented fix, awaiting the owner's decision)
- [x] 3.2 A broken attack and a broken fix each make the run fail, then both
  are reverted
- [x] 3.3 `tests/run.sh` passes end to end (all images rebuilt, all tests):
  50 tests, everything green except the sqli-insert defect
