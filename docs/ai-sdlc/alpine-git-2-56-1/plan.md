# Plan: alpine/git v2.45.2 to v2.56.1 in the Tekton pipelines and golden-path templates

Traces to AC-BETA-06 (no high or critical finding in a deployed image), goal #3054, pipeline images #3116 and
epic #1805. The owner approved this bump on 2026-12-17, knowing one fixable HIGH remains. Scanned with Trivy
(HIGH+CRITICAL, linux/amd64, `--image-src remote`): `alpine/git:v2.45.2` has 11 critical and 53 high findings
(`scripts/aks-image-findings.sh` on fawkes-dev-aks, 2026-12-17); `v2.56.1` has 0 critical and 1 high.

`v2.56.1` is the newest tag on Docker Hub. The remaining finding is `sqlite-libs` CVE-2026-119586, fixed in
3.54.1-r1, which the image has not picked up. It goes on the #3054 acceptance list, dated 2026-12-17.

Files: two Tekton files under `platform/apps/tekton/` and the three golden-path skeletons under `templates/`. The
skeletons move with them because the pin guard requires every file that sets `alpine/git` to agree. With this plan
that is six files, over the five-file guideline, with the owner's approval.

## Verification Strategy

- `tests/unit/test_version_pins.py::test_versions_are_pinned_and_agree` went red when only the two `platform/`
  files moved (the skeletons still said v2.45.2) and is green with all five at v2.56.1.
- Every changed YAML file parses, and `v2.45.2` no longer appears outside docs.
- After merge, a `golden-path-verification` run on python, java and nodejs-fawkes-path is green; the clone and
  commit-status steps that use this image are the ones that could change behaviour.
