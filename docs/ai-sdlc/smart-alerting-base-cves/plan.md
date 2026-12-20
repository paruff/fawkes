# Plan: upgrade Debian packages in the smart-alerting image

Smart Alerting CI/CD runs #54, #56 and #58 failed the main-branch Trivy scan on 18
fixed HIGH CVEs in the `python:3.13.15-slim` base (apt, glibc, openssl, zlib, shadow,
zstd, pcre2). One `apt-get upgrade` layer, as in dora-metrics and space-metrics.

## Verification Strategy

- Before: run #58's Security Scan reports `Total: 18 (HIGH: 18, CRITICAL: 0)` for debian.
- After merge: the next main run's Security Scan reports 0 debian findings and the
  Sign & Attest and Update GitOps jobs run.
- The workflow's Test job passes on this PR.
