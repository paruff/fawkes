# Plan: rebuild space-metrics on the current Python base with OS updates

Traces to AC-BETA-06 (no high or critical finding in a deployed image), goal #3054, epic #1805, under the
owner's option C (2026-12-15). The deployed `fawkes-space-metrics` images carried 109 high or critical
findings, 62 of them with a fixed version, because the Dockerfile pinned `python:3.13.14-slim` and never
ran `apt-get upgrade`. `dora-metrics` already uses `python:3.13.15-slim` plus `apt-get upgrade`.

This PR changes the build only. The running image changes when the `service-images` workflow publishes it
and the platform pin moves; that is a separate step.

## Verification Strategy

- `tests/unit/test_space_metrics_image_base.py`: the base equals dora-metrics' base, and the Dockerfile runs
  `apt-get update && apt-get upgrade -y` and removes the apt lists. Written red first.
- The `service-images` workflow builds the image and runs `scripts/smoke-service-image.sh` (starts it, checks `/health`).
- After the rebuilt image is deployed: `scripts/aks-image-findings.sh` shows the image with no finding that
  has a fixed version; what is left has no fix and goes to the acceptance list (#3054, option C).
