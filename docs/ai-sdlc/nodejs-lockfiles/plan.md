# Plan: lock files for the Node.js sample and template

Their Dockerfiles run `npm ci` without a lock file, so neither image builds.

## Verification Strategy

- `pytest tests/unit/test_npm_lockfiles.py`.
- The sample and a rendered template build and answer `/health`.
