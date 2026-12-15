# Plan: a check for findings in the images deployed on AKS

Traces to AC-BETA-06 and the Beta-on-AKS sequence (paruff/fawkes#1805, goal #3054).
The owner's bar (2026-12-12): no high or critical finding in any image running on
`fawkes-dev-aks`. This plan covers the first VERIFY item of #3054, the check itself.
Fixing or accepting each finding is separate work on the issue.

## Verification Strategy

- `tests/unit/test_aks_image_findings.py` runs `scripts/aks-image-findings.sh` against stub
  `kubectl` and `trivy`: each finding is printed, a repeated image is scanned once, the
  given `--context` is used, a clean cluster exits 0, and an image that cannot be scanned
  exits 2 (never a pass). Written red first.
- First real run on `fawkes-dev-aks`, 2026-12-15: 84 images, 2538 high or critical
  findings, 3 images not scanned (Docker Hub rate limit). The result is in the PR.
- Done when the script exits 0 on `fawkes-dev-aks` with no image left unscanned, or each
  remaining finding has a written owner acceptance on #3054.
