# Plan: python 3.13.15-slim to 3.13.18-slim in the golden-path Tekton pipeline

Traces to pipeline images #3116, goal #3054 (AC-BETA-06) and epic #1805. The owner approved the #3116 version
bumps on 2026-12-15 (option C). `docker.io/library/python:3.13.15-slim` had 69 high or critical findings, 22 with a
fixed version and 1 critical (Trivy, HIGH+CRITICAL, linux/amd64, scanned on fawkes-dev-aks 2026-12-15, #3116).
`3.13.18-slim` is the newest 3.13 patch tag on Docker Hub (pushed 2026-11-28, checked 2026-12-17).

Scope: the image of the Python `lint` and `test` steps only, in `platform/apps/tekton/golden-path-pipeline.yaml` and
the python-service skeleton's `tekton-pipeline.yaml`. The service Dockerfiles (`services/*`, the skeleton
`Dockerfile`, the test fixture) build deployed images and stay on 3.13.15 here; `tests/unit/version_pin_exceptions.yaml`
already allows both versions under #2379. One image per PR, as #3116 asks.

How the change reaches the cluster: the Argo CD Application in `platform/apps/tekton/tekton-application.yaml` syncs
`platform/apps/tekton` from `main` with automated sync, so merging updates the `golden-path` Pipeline on the cluster,
and the next PipelineRun of `python-fawkes-path` pulls the new image for its lint and test steps.

## Verification Strategy

- `tests/unit/test_tekton_python_image.py` went red on main (both files said 3.13.15) and is green with both at
  3.13.18. `tests/unit/test_version_pins.py` stays green.
- Both changed YAML files parse.
- Not done before merge: a Trivy scan of `python:3.13.18-slim` (no scanner in the authoring session).
- After merge: Argo CD shows the `tekton` app Synced and Healthy at the merge commit; a `golden-path-verification`
  run is green for python-fawkes-path (lint and test are the only steps this image runs); and
  `scripts/aks-image-findings.sh` shows `python:3.13.18-slim` with no fixable high or critical finding, or the
  leftovers go on `docs/reference/accepted-image-findings.md` (#3214).
