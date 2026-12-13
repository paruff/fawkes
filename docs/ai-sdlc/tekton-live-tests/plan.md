# Plan: golden-path-tekton BDD feature becomes smoke and unit tests

KL-19, paruff/fawkes#2702. `golden-path-tekton.feature` (6 scenarios) held real live checks, but two were broken: the
EventListener scenario looked for `github-listener` (the listener is `github-push-listener`), and the task-order
scenario expected a list without `secrets-scan` and `lint-and-test-java`.

- `tests/smoke/test_tekton.py` (`make test-live`): controllers and the core interceptors available, the cluster's
  Pipeline has the repo's tasks in order (drift check), the latest finished `build-and-push` TaskRun succeeded, the
  EventListener pod is ready, and the interceptor rejects a push with a bad signature and one with none.
- `tests/unit/test_quality_gates_wiring.py`: new check that the Trivy step has a timeout.
- `tests/acceptance/run-test.sh` runs the smoke file instead of the feature.

Not ported: the end-to-end scenario created a PipelineRun that pushes an image and promotes via GitOps. Smoke tests do
not mutate the cluster; the full flow is `scripts/validate-golden-path-pipeline.sh` (`make validate-at-e1-004`).

## Verification Strategy

- `fawkes-dev-aks`: 7 pass. `k3s-lan`: the latest-build and webhook tests fail for real reasons (no TaskRun has ever
  run there, and `github-webhook-secret` is missing so the interceptor cannot check signatures). The LAN release gate
  does not run this file.
- Red: all 7 smoke tests failed with `NS = "monitoring"`; removing the Trivy step timeout failed the unit test.
