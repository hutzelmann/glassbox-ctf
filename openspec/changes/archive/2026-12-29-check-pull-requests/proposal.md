## Why

Images are first built when a change is already on `main` and being published. Pull
requests, among them the weekly dependency updates, have no check.

## What Changes

- Add `.github/workflows/check.yml`, run on pull requests: build the platform chain
  and every challenge on amd64 from local tags, start Psalm, run the native
  self-test. Nothing is pushed and no secret is used.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `build-and-publish`: one added requirement.

## Impact

- CI only. No image or challenge changes; the publishing workflow is untouched.
- Not covered: arm64 builds and clicking through a challenge in a browser.
