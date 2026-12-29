## 1. Shared parts and rules

- [ ] 1.1 Split the page helpers of `pages.py` into `PageChecks` and add
  `tests/solution.py` with the `Solution` and `NativeSolution` bases (Save
  through the Fix editor, poll with a deadline)
- [ ] 1.2 Make the runner fail a challenge that ships a `critical.<ext>`
  without `test_solution.py`
- [ ] 1.3 Add `tests/elf.py`, the address reader for the binary rungs
- [ ] 1.4 Correct `AGENTS.md`, `tests/README.md` and `openspec/config.yaml`

## 2. The challenges

- [ ] 2.1 `sqli-login`: the reference, shown working before the rest
- [ ] 2.2 `sqli-blind`: boolean and LIKE channels, timing against a measured
  baseline, the hidden table
- [ ] 2.3 `sqli-insert`: the two-row break-out that exfiltrates the stored
  secret, and the forged account with a self-chosen hash
- [ ] 2.4 `xss-light`: the reflected script, the session cookie it reads
- [ ] 2.5 `xss-shop`: the forged `.quantity` and `.item` elements on the
  packaging page
- [ ] 2.6 `xss-cookie`: login with a handed-out cookie, the admin bot chain
  through chat, exfiltration into the analytics log
- [ ] 2.7 `ret2win`: payload with `win()`'s address read from the binary
- [ ] 2.8 `ret2libc`: the documented ROP chain with addresses read from the
  binary, flag out of the shell
- [ ] 2.9 `hello`: the documented first flag

## 3. Verify

- [ ] 3.1 Each challenge's solution test passes on an image built from this
  checkout, one challenge at a time
- [ ] 3.2 A broken attack and a broken fix each make the run fail, then both
  are reverted
- [ ] 3.3 `tests/run.sh` passes end to end (all images rebuilt, all tests)
