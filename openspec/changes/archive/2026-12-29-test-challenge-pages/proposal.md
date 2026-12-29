## Why

The check on pull requests only proves that the images build. Whether the pages still
work after an update, such as PHP 8.5 to 8.6, had to be clicked through by hand.

## What Changes

- Add `test_pages.py` to every challenge folder: starts the challenge container and uses
  its pages with normal input, at every debug level, including the Fix editor, `lint.php`
  and the database. Any PHP message in a page or in the container log fails the test.
- Add `tests/` with what they share: the runner, the container start, the common page
  checks and the checks of the platform. It names no challenge.
- Add `tests/run.sh`: builds all images, runs the native self-test and the page tests.
  One command, locally with podman and in CI with docker.
- `check.yml` calls it instead of carrying the build commands itself.

The tests use only the Python standard library, which the CI runner already has, so the
images and the toolchain gain no tool.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `build-and-publish`: one added requirement.

## Impact

- CI and tests only. No image changes: `xss-cookie` now copies its one Python file by
  name, so that no test file gets in. The publishing workflow is untouched. A new
  challenge is still published by adding its folder, but the check asks for its
  `test_pages.py`.
- Not covered, on purpose: solving a challenge, any attack input, and the fixes in
  `solution.md`. Also not covered: arm64, the look of a page, and the SQL and C editor
  bundles in a real browser (they are only checked to be delivered).
