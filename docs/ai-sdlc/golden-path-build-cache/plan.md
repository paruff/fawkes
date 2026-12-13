# Golden-path build cache (#2951)

Kaniko ran with `--cache=true`, so the `RUN apt-get update && apt-get upgrade -y` layer was
reused from an earlier build. The image kept OpenSSL `3.5.9-1~deb13u1`, Trivy failed
`scan-image` on six HIGH findings and `gitops-promote` never ran (run `python-fawkes-path-9tbjj`).

## Change

Remove `--cache=true` from the `build-and-push` step of
`platform/apps/tekton/golden-path-pipeline.yaml`. Builds take longer; each image gets the fixes
available on the day it is built. `scan-image` is unchanged. The three skeleton pipelines follow in a second PR.

## Verification Strategy

- `tests/unit/test_pipeline_build_cache.py` fails on `main` and passes with the flag removed.
- `test_quality_gates_wiring.py` and `test_pipeline_signs_and_sboms.py` stay green.
- After Argo CD syncs, a new push to `paruff/python-fawkes-path` produces a PipelineRun with
  `Succeeded=True` (Issue #2951 VERIFY block).
