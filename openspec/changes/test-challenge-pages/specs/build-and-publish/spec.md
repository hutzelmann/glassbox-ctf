## ADDED Requirements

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
