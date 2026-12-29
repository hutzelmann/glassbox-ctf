## ADDED Requirements

### Requirement: Pull requests build every image without publishing

CI SHALL build the `platform/` images and every discovered challenge for each pull
request, using the pull request's own base images rather than the published ones. It
SHALL run the native family self-test, SHALL NOT push any image and SHALL NOT need a
secret. The pull request build MAY be limited to `linux/amd64`.

#### Scenario: A platform change breaks a challenge

- **WHEN** a pull request changes `platform/` so that a challenge no longer builds
- **THEN** the check fails before anything reaches `main`
