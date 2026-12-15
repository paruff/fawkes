# Plan: Trivy 0.74.0 / v0.73.0 to 0.77.0, one version everywhere

Traces to AC-BETA-06 (no high or critical finding in a deployed image), goal #3054, epic #1805. Owner approved the
bump and the edit to `.github/workflows/security-and-terraform.yml` on 2026-12-15. Scanned with Trivy itself
(HIGH+CRITICAL, linux/amd64): the `aquasec/trivy:0.74.0` image has 47 findings (1 critical), `0.77.0` has 2.

Trivy was split between v0.73.0 (CI install) and 0.74.0 (Tekton image) under an exception for #2385. This change
removes the exception and moves every pin to 0.77.0: the CI workflow, the golden-path pipeline (3 steps), the
trivy README, and the three template skeletons (java, nodejs, python) that scaffold new services. That is eight
files, over the five-file guideline, because the pin guard requires one version everywhere; each edit is the same
version string.

## Verification Strategy

- `tests/unit/test_version_pins.py::test_versions_are_pinned_and_agree` is the guard. It went red when the
  exception was removed (versions disagreed across the repo) and is green when all pins are 0.77.0.
- Trivy 0.74 to 0.77 may change flags or output; not checked here. A `golden-path-verification` run after the
  pipeline change reaches the cluster is the proof, and any scan step failure there means revert this PR.
- The CI workflow's own run on this PR exercises the v0.77.0 install and scan.
