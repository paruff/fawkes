# Plan: CI builds the service images

Found by the 2026-11-29 service testing: images did not build, crashed on start
or could not migrate, and no check noticed (#2470).

## Approach

A workflow builds each changed `services/**/Dockerfile` without pushing, imports
the app in the image and parses its Alembic config.

## Verification Strategy

- actionlint and workflow schema checks (pre-commit).
- On the PR, every image builds, because the workflow itself changed.
- A seeded fault on the PR branch makes the check fail; then it is reverted.
