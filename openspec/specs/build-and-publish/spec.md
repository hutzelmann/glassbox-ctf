# build-and-publish Specification

## Purpose
Defines how CI discovers, builds, and publishes images so that adding a challenge
requires no edit to the pipeline and the base-image chain is always built in the
right order.

## Requirements

### Requirement: Challenges are auto-discovered

CI SHALL discover challenges by scanning the `challenges/` tree for `Dockerfile`s
rather than from a hand-maintained list. Adding a challenge SHALL require only
adding its folder.

#### Scenario: New challenge builds with no pipeline edit

- **WHEN** a new challenge folder containing a `Dockerfile` is pushed to `main`
- **THEN** CI builds and publishes it without any change to the workflow file

### Requirement: The base chain is built before challenges

CI SHALL build and push the `platform/` images before challenge images, in
dependency order: `harness` first, then each family image that builds `FROM` the
harness (`php`, `native`), then the challenges. A challenge build SHALL be able to
pull its family base image.

#### Scenario: Harness precedes php precedes challenges

- **WHEN** a CI run starts
- **THEN** `harness` is published, then `php`, then the challenges that depend on
  `php`

#### Scenario: Native family built in the base chain

- **WHEN** a CI run starts
- **THEN** the `native` family image is built `FROM` the published `harness` and
  pushed as `glassbox-ctf-native` before the challenges that depend on it

### Requirement: Family is resolved per challenge, tolerating standalone images

CI SHALL determine each challenge's base image from that challenge's own
`Dockerfile` (its `ARG BASE_IMAGE` default). A challenge that does not descend
from a glass-box base image (e.g. `runtime-check`) SHALL still build and publish
standalone.

#### Scenario: Standalone smoke-test still publishes

- **WHEN** `runtime-check`, which builds `FROM alpine`, is discovered
- **THEN** it is built and published as `glassbox-ctf-runtime-check` without
  requiring a glass-box family base

### Requirement: Multi-architecture publishing to GHCR

Every image SHALL be published to `ghcr.io/<owner>/glassbox-ctf-<name>` on push to
`main`, for `linux/amd64` and `linux/arm64`. No image SHALL be restricted to a subset
of architectures: every published image SHALL provide both, so any host selects a
native image with no `--platform` or architecture flag. A challenge whose exploitable
binary targets a single architecture SHALL still publish its container for both host
architectures and run that binary on the non-matching host through the emulation layer
its family image provides, rather than restricting the image's platforms.

#### Scenario: Two-arch tags on main

- **WHEN** a push to `main` completes CI for any challenge
- **THEN** its image is available for both `linux/amd64` and `linux/arm64` under its
  `glassbox-ctf-<name>` tag

#### Scenario: Challenge restricts its publish platforms

- **WHEN** any challenge is built, including a binary rung (`ret2win`, `ret2libc`)
  whose exploitable binary targets a single architecture (x86-64)
- **THEN** its image is still published for both `linux/amd64` and `linux/arm64`; the
  per-challenge platform-restriction mechanism has been removed, so no challenge
  restricts its platforms (the binary rungs keep their binary single-arch via
  `nbuild --arch` and run it under `qemu-user` on the non-matching host instead)

### Requirement: Pull requests build every image without publishing

CI SHALL build the `platform/` images and every discovered challenge for each pull
request, using the pull request's own base images rather than the published ones. It
SHALL run the native family self-test, SHALL NOT push any image and SHALL NOT need a
secret. The pull request build MAY be limited to `linux/amd64`.

#### Scenario: A platform change breaks a challenge

- **WHEN** a pull request changes `platform/` so that a challenge no longer builds
- **THEN** the check fails before anything reaches `main`

### Requirement: Pull requests test the challenge pages

CI SHALL start every built challenge for each pull request and use its pages with normal
input, at every debug level, including the Fix editor and the linter. A PHP message in a
page or in the container log SHALL fail the check. The same command SHALL work locally
with podman. The page tests SHALL NOT contain exploits, flags or fixes.
Tests of one challenge SHALL live in the folder of that challenge and SHALL NOT end up in
its image.

#### Scenario: A PHP update deprecates a call

- **WHEN** a pull request updates the PHP base image and a page then raises a deprecation
- **THEN** the check fails and names the page and the message

#### Scenario: A challenge without a test

- **WHEN** a pull request adds a challenge without a test that runs, or a page that its
  tests do not name
- **THEN** the check fails instead of leaving it untested

### Requirement: Pull requests prove the documented solutions

CI SHALL start every challenge that documents an attack and prove its
documented solution on a container the test itself starts. The proof SHALL
have three parts: the documented attack reaches its documented goal on the
shipped code, the documented fix saved through the Fix editor makes the same
attack fail, and normal use still works after the fix. The solution tests
SHALL use only the payloads and fixes the challenge's `solution.md`
documents.

#### Scenario: An update breaks the documented attack

- **WHEN** a pull request changes a challenge or a base image so the
  documented payload no longer reaches its documented goal
- **THEN** the check fails and names the challenge

#### Scenario: The documented fix stops stopping the attack

- **WHEN** the Fix editor no longer applies the documented fix, or the fixed
  code no longer neutralizes the documented payload
- **THEN** the check fails instead of reporting the challenge solved

#### Scenario: Normal use breaks behind the fix

- **WHEN** the documented fix is applied and a normal visitor can no longer
use the challenge
- **THEN** the check fails

### Requirement: A challenge that documents an attack ships a solution test

Every challenge folder that ships a `critical.<ext>` SHALL also ship a
`test_solution.py`, and the run SHALL fail without it. Attacks, flags and
fixes SHALL stay out of `test_pages.py`; they belong in `test_solution.py`,
which SHALL NOT end up in the image.

#### Scenario: A challenge with a documented attack but no solution test

- **WHEN** a pull request adds a challenge that ships a `critical.<ext>` and
  no `test_solution.py`
- **THEN** the run fails instead of leaving the documented solution untested
