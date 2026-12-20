# Plan: aks-image-findings.sh scans images from their registry

Traces to AC-BETA-06 (no high or critical finding in a deployed image), goal #3054, epic #1805, owner option C
(2026-12-15). The script let Trivy choose where to read each image from, so on a machine with a Docker daemon it
pulled through the daemon and hit Docker Hub's anonymous rate limit part-way through (the first full sweep scanned
42 of 82 images). With `--image-src remote` Trivy reads the registry directly: no daemon, no local copy, same answer
anywhere, and it is the mode the 2026-12-15 inventory used.

Change: `scripts/aks-image-findings.sh` passes `--image-src remote`. Nothing else.

## Verification Strategy

- `tests/unit/test_aks_image_findings.py::test_scans_the_registry_image_not_a_local_copy` records Trivy's arguments in
  the stub and requires the flag on every call. Written red first (the flag was missing), now green with the other 5 tests.
- Docker Hub's rate limit can still stop a full run; the script exits 2 for an image it cannot scan, so that is never
  read as a pass. Authenticated pulls or a mirror (`mirror.gcr.io` worked for Docker Hub images) remain a separate question.
