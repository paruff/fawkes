# Plan: rebuild space-metrics on the current Python base with OS updates

Traces to AC-BETA-06 (no high or critical finding in a deployed image), goal #3054, epic #1805, under the
owner's option C (2026-12-15). The deployed `fawkes-space-metrics` images carried 109 high or critical
findings, 62 of them with a fixed version, because the Dockerfile pinned `python:3.13.14-slim` and never
ran `apt-get upgrade`. `dora-metrics` already uses `python:3.13.15-slim` plus `apt-get upgrade`.

This PR changes the build only. The running image changes when the `service-images` workflow publishes it
and the platform pin moves; that is a separate step.

## Move to Alpine (2026-12-23)

The Debian image still had 53 high or critical findings, none with a fixed version, so no rebuild could clear them. Bases
measured with Trivy on 2026-12-23 (HIGH and CRITICAL, linux/amd64):

| Base image | Findings | With a fix |
| --- | --- | --- |
| `python:3.13-slim` | 58 | 5 |
| `gcr.io/distroless/python3-debian13:nonroot` | 51 | 0 |
| `python:3.13-alpine` | 9 | 9 |
| `cgr.dev/chainguard/python:latest` | 0 | 0 |

Alpine is chosen. Distroless no longer helps: it had 34 on 2026-12-15. The Chainguard image is only free as `latest`, so
its Python version would move on its own. Alpine uses musl instead of glibc; every compiled dependency has a musl wheel.

This replaces the Debian base and `apt-get upgrade` described above.

## Verification Strategy

- `tests/unit/test_space_metrics_image_base.py`: the base is a pinned Alpine Python, the build runs `apk upgrade`, and the
  user is 1000:1000 as the deployment expects. Written red first.
- Trivy on both images built the same day: 53 findings before, 0 after.
- The service's own tests on `python:3.13.18-alpine3.25`: 73 passed.
- Started with the deployment's limits (read-only root, user 1000, no capabilities, 512Mi): healthy.
- The `service-images` workflow builds the image and runs `scripts/smoke-service-image.sh` (starts it, checks `/health`).
- After the rebuilt image is deployed: `scripts/aks-image-findings.sh` shows the image with no finding that
  has a fixed version; what is left has no fix and goes to the acceptance list (#3054, option C).
