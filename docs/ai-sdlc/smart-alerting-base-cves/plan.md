# Plan: upgrade Debian packages in the smart-alerting image

Smart Alerting CI/CD runs #54, #56 and #58 failed the main-branch Trivy scan on 18
fixed HIGH CVEs in the `python:3.13.15-slim` base (apt, glibc, openssl, zlib, shadow,
zstd, pcre2). One `apt-get upgrade` layer, as in dora-metrics and space-metrics.

## Move to Alpine (2026-12-23)

After that upgrade the image still had 53 high findings, none with a fixed version, so no rebuild on Debian could clear
them (#3124). The base becomes `python:3.13.18-alpine3.25` with `apk upgrade`, as in space-metrics
(`docs/ai-sdlc/space-metrics-image-base/plan.md` compares the bases).

## Verification Strategy

- Before: run #58's Security Scan reports `Total: 18 (HIGH: 18, CRITICAL: 0)` for debian.
- After merge: the next main run's Security Scan reports 0 debian findings and the
  Sign & Attest and Update GitOps jobs run.
- The workflow's Test job passes on this PR.

For the move to Alpine:

- `tests/unit/test_smart_alerting_image_base.py`: pinned Alpine base, `apk upgrade`, user 1000:1000. Written red first.
- Trivy on both images built the same day: 53 findings before, 0 after.
- `scripts/smoke-service-image.sh smart-alerting` passes, and so do the service's 76 tests on Alpine.
- After deploy: `scripts/aks-image-findings.sh --release-gate` lists nothing for the image.
