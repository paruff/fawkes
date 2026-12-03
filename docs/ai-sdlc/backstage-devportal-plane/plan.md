# Plan: verify that a Backstage template run produces a working service

Part of Goal 5 of [client-scale-delivery](../client-scale-delivery/plan.md), #2354 (script: #2354, scope note: #1950).

## Approach

`scripts/validate-golden-path-devportal.sh --repo OWNER/NAME` checks that a template run produced a GitHub
repo, a catalog entry and a first PipelineRun. `golden-path-verification` runs it in its own step, because
it needs `--repo`, and fails the plane until `DEVPORTAL_SCAFFOLD_REPO` names a scaffolded service.

## Verification Strategy

- `pytest tests/unit/test_devportal_plane_workflow.py`.
- The script exits 2 on a malformed repo and 1 when any check fails.
- After a template has run: the script exits 0 against the scaffolded repo, and the `golden-path-verification` run is green.
