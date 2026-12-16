# Plan: the space-metrics image passes the golden-path security scan

CI now publishes `ghcr.io/paruff/fawkes-space-metrics` (#2964, #3112), but the main build of 2026-12-15 stopped at
Security Scan: 9 CRITICAL/HIGH findings. Sign & Attest and Update GitOps are skipped after a failed scan, so no pin PR
was opened and the cluster still points at tag `70dcb58a`, which was never published. That leaves the `space-metrics`
Argo CD application Degraded and `make check-lan-cluster` red.

Two causes, two changes in `services/space-metrics/`:

- **starlette 0.38.6 (3 HIGH).** `fastapi==0.115.0` caps starlette below 0.39. `fastapi==0.136.0` resolves starlette
  1.10.0, which is past the fixed versions (0.40.0, 1.1.0, 1.3.1).
- **certifi, urllib3, msgpack, setuptools (1 CRITICAL, 5 HIGH).** These are not application dependencies. They are
  pip's own vendored copies (`pip/_vendor/vendor.txt`), and Trivy reports them. Upgrading pip to 26.3.1 clears
  certifi, urllib3 and msgpack but not setuptools 70.3.0, and nothing needs pip at runtime, so the Dockerfile
  uninstalls pip after installing the requirements.

## Rollout, in this order

1. Merge. The push run builds, scans, signs and opens the GitOps PR that pins the new tag.
2. Merge the GitOps PR. Argo CD replaces the pending pod with the new image.
3. `make check-lan-cluster` no longer lists `space-metrics`.

## Verification Strategy

- Red: `docker build services/space-metrics`, then `trivy image --severity CRITICAL,HIGH --ignore-unfixed` reports the
  9 findings above (plus two Debian `passwd` findings from a stale cached apt layer, not present in CI).
- Green: the same build with `--no-cache` reports 0 findings.
- space-metrics tests on Python 3.13.15 with fastapi 0.136.0 and starlette 1.10.0: `69 passed`.
- `scripts/smoke-service-image.sh space-metrics <image>` passes on the image built from this branch, against Postgres.
- After merge: the Space Metrics CI/CD push run has Security Scan, Sign & Attest and Update GitOps green, and the
  `space-metrics` Argo CD application is Healthy on k3s-lan.
