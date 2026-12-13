# Plan: fawkes Tracer Bullet Alpha

**Traces to:** [`spec.md`](spec.md) → [`intent.md`](intent.md)

This plan lists no tasks. The sequence is
[Phase 6 of the suite plan](https://github.com/paruff/uFawkes.dev/blob/main/docs/ai-sdlc/suite-release/plan.md#phase-6--fawkes-alpha--dojo-06-gate-ac-fawkes-0104),
and the tasks are the Alpha epic's children (paruff/fawkes#1804) on
[Project #7](https://github.com/users/paruff/projects/7).
The findings of the 2026-11-13 suite audit are the sub-issues of
paruff/fawkes#2314, which sits beside the Alpha epic; only paruff/fawkes#2310
bears on an Alpha criterion.

## Verification Strategy

| Criterion | Evidence |
| --- | --- |
| AC-FAWKES-01 | One CI run plus the ArgoCD sync history, linked (paruff/fawkes#1858) |
| AC-FAWKES-02 | A screenshot plus the PromQL behind each panel. Each expression names a rule or metric the manifests produce, shown by a script over the dashboard JSON (paruff/fawkes#2310) |
| AC-FAWKES-03 | paruff/fawkes#2004 and paruff/fawkes#1797 closed, with linked PRs |
| AC-FAWKES-04 | The suite's AC-SUITE-01 check, plus a README review |

paruff/fawkes#2344: `scripts/run-unit-tests.sh` passes without the removed suite,
and `git grep emit-dora-event` finds only the changelog and this plan.

paruff/fawkes#2322: `tests/unit/test_canary_analysis_template.py` for the two
conditions, the query run through `promtool test rules`, and then an AnalysisRun
from a cluster for a rollout that has served no 5xx.

paruff/fawkes#2314, per-service panels: `tests/unit/test_dora_rules_and_dashboards.py`
requires the three `_by_app` rules in the live map and on the dashboard, and the
queries are run through `promtool test rules`. Values still need a cluster.

paruff/fawkes#2312, DevLake removal: `tests/unit/test_devlake_removed.py` finds no
DevLake file or receiver, and `tests/unit/test_golden_path_dora_plane.py` runs the
repointed DORA plane against a stub cluster. A real cluster run is still owed.

paruff/fawkes#2314, per-service lead time: the drift test requires the rule, its
panel and the `<service>-pipeline` name in every golden-path template; the query is
run through `promtool test rules`. Values still need a cluster.

paruff/fawkes#1804, monitoring UIs off the public load balancer:
`tests/unit/test_monitoring_not_public.py`, then on AKS the three hosts return
404 on the public IP.

paruff/fawkes#1797: `tests/unit/test_no_committed_credentials.py`, then on AKS
`scripts/store-secrets.sh` and the CloudNativePG roles reconcile.

paruff/fawkes#1858: `tests/unit/test_webhook_runs_golden_path.py`, then a real
push to python-fawkes-path gives one green PipelineRun and a Running pod.

paruff/fawkes#1858, webhook interceptors and Grafana rollout: the same two unit
test files, then on AKS a signed non-main push logs no interceptor error.

paruff/fawkes#1858, unused volume claim: the same unit test, then on AKS the
`tekton` Application finishes its sync.

paruff/fawkes#1808, crash-loop chat notification:
`tests/unit/test_alertmanager_chat_webhook.py`, then on AKS
`make test-live` (`tests/smoke/test_prometheus_stack.py`) with the webhook Secret created, and a real chat
message from a crash-looping test pod.

paruff/fawkes#1808, Slack webhook kept in OpenBao: `tests/unit/test_openbao_secrets.py`
and `tests/unit/test_alertmanager_chat_webhook.py`, then on AKS, after
`scripts/put-secret.sh monitoring alertmanager-slack-webhook slack-webhook-url=-`,
the Secret exists and the Alertmanager log shows no `slack-webhook-url: no such file`.

paruff/fawkes#1857, restart count in the crash-loop message:
`tests/unit/test_alertmanager_chat_webhook.py`, the rendered rule through
`promtool test rules`, then on AKS a crash-looping test pod's Slack message gives
its restart count.

paruff/fawkes#1808, Argo CD metrics: `tests/unit/test_argocd_metrics_scraped.py`,
then on AKS `argocd_app_sync_total` returns a series and
`dora:deployment_frequency:rate30d` has a value.

paruff/fawkes#1661: `tests/unit/test_tekton_app_syncs.py`, then on AKS the `tekton`
Application reads `Synced` after a PipelineRun.

paruff/fawkes#1804, sign and SBOM: `tests/unit/test_pipeline_signs_and_sboms.py`,
then on AKS a run whose image passes `cosign verify` and
`cosign verify-attestation --type cyclonedx`.

paruff/fawkes#2314, first syncs: the `promtool-test-rules` hook and
`tests/unit/test_dora_rules_and_dashboards.py`, then on AKS no DORA panel reads
`No data` or `NaN` for an application that has synced.

paruff/fawkes#2314, dora-metrics publish: `scripts/smoke-service-image.sh dora-metrics`
and a clean Trivy scan of the built image, then on AKS the pod is Ready and
`dora:fawkes_repo_deployment_frequency:rate30d` has a value.

paruff/fawkes#2314, `dora-metrics` image `f398001`: on AKS the pod is Ready and both
`fawkes-on-fawkes` panels show a value.

paruff/fawkes#2314, `dora-metrics` image `986b609`: on AKS the pod is Ready and both
`fawkes-on-fawkes` panels show a value.

paruff/fawkes#2314, one series per repo: the `promtool-test-rules` hook, then on AKS
each `fawkes-on-fawkes` panel shows one value.

### Make commands

Per [the suite's rule for `make` commands](https://github.com/paruff/uFawkes.dev/blob/main/docs/ai-sdlc/suite-release/spec.md#make-verification-commands). `make validate` runs the hooks and needs no cluster; `make validate-cluster` checks manifests in a running one. `make lint` is an alias of `make validate`.

| Command | Proves | Needs |
| --- | --- | --- |
| `make validate` (alias: `make lint`) | Every pre-commit hook passes on every file | Nothing |
| `make format-check` | No file needs formatting | Nothing |
| `make test-unit`, `make test-bats` | Unit tests and the shell scripts' BATS tests pass | Nothing |
| `make terraform-validate` | The Terraform configurations are valid | Terraform |
| `make k8s-validate` | The Kubernetes manifests are valid | kubeval, kustomize, kubectl |
| `make dev-up`, then `make validate-cluster` | The local platform starts on k3d, and its manifests pass the policy checks | Docker, k3d, kubectl, helm |
| `make test-all` | Unit, BATS, BDD and integration tests pass | `make dev-up` first |
| `make doctor` | This clone's hooks are installed and its tools are present | Nothing |
