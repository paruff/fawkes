# Plan: build dora-metrics on Alpine

Traces to #3124 and AC-BETA-06 (epic #3228). The Debian image has 85 high findings when built today, none with a fixed
version, so no rebuild can clear them. The deployed one had 95.

## Changes

- The base becomes `python:3.13.18-alpine3.25` with `apk upgrade`, as in space-metrics
  (`docs/ai-sdlc/space-metrics-image-base/plan.md` compares the bases).
- `gh` is the official 2.108.0 release, checked against its published SHA-256. Alpine's `github-cli` package is 2.106.0 and
  has 6 high findings. Trivy skips programs that `apk` installed, so an image scan would not have shown them.
- The health check uses Python, so `curl` is no longer installed.

`gh` is now pinned, so it needs a bump by hand. The scan shows when one is due, because Trivy reads this copy.

## Verification Strategy

- `tests/unit/test_dora_metrics_image_base.py`: pinned Alpine base, `apk upgrade`, user 1000:1000, pinned and checksummed
  `gh`, no `curl`. Written red first.
- Trivy on both images built the same day: 85 findings before, 0 after, with the 156 Go libraries inside `gh` listed.
- A build with a wrong checksum fails.
- `scripts/smoke-service-image.sh dora-metrics` passes, and so do the service's 14 tests on Alpine.
- After deploy: `fawkes_repo_dora_last_success_timestamp_seconds` advances every 10 minutes, which proves `gh` reaches GitHub
  from the cluster.
