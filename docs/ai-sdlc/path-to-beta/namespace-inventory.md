# Namespace inventory: where `python-fawkes-path` assumes namespace `fawkes`

Step 1 of #2302 (goal #2352). Read from `main` on 2026-12-01 with `grep`; line numbers move, so re-run the greps before the move. Nothing here is verified on a cluster except the AKS facts marked so.

## Workload (`paruff/python-fawkes-path-gitops`, root of the repo)

| Object | File | Namespace set by |
| --- | --- | --- |
| Rollout `python-fawkes-path` (not a Deployment) | `deployment.yaml:38` | `kustomization.yaml` `namespace: fawkes` |
| ServiceAccount | `serviceaccount.yaml:25` | hard-coded `fawkes` |
| ServiceMonitor | `servicemonitor.yaml:34` | hard-coded `fawkes` |
| AnalysisTemplate `python-fawkes-path-canary-success` | `analysis-template.yaml` | hard-coded `fawkes` (copied from fawkes at gitops#16) |

Hard-coded namespaces in the ServiceAccount, ServiceMonitor and AnalysisTemplate override the kustomize `namespace:`, so overlays must patch them, not just set a namespace.

## This repo

| File | Line | What it names |
| --- | --- | --- |
| `platform/apps/golden-paths/python-fawkes-path/config.yaml` and `platform/bootstrap/golden-paths-applicationset.yaml` | env list | `namespace: fawkes` (the one environment from #2300) |
| `platform/bootstrap/project-golden-paths.yaml` | destinations | only `fawkes` is allowed |
| `platform/apps/python-fawkes-path/python-fawkes-path-analysis-template.yaml` | 50, 87 | `namespace: fawkes`, a `port-forward -n fawkes` comment; read by `tests/unit/test_canary_analysis_template.py` |
| `platform/apps/python-fawkes-path/python-fawkes-path-{alpha,beta,prod}-applicationset.yaml` | 70 / 70 / 67 | `fawkes-alpha`, `fawkes-beta`, `fawkes-prod`: **not** the `fawkes-python-<env>` names #2302 wants; the step 6 deletion removes them |
| `platform/apps/tekton/golden-path-pipeline.yaml` | 47, 57 | `fawkes` (the pipeline and its pod run here) |
| `platform/apps/tekton/eventlistener-github-skeleton.yaml` | 38-300, 12 places | `fawkes` (EventListener, triggers, ServiceAccount) |

Tekton lives in `fawkes` and #2302 says not to move platform infrastructure, so the pipeline's namespace stays and the pipeline must deploy *into* the new namespaces.

## Scripts

Seven of the eight `scripts/validate-golden-path-*.sh` already read `NAMESPACE="${NAMESPACE:-fawkes}"` (devex, gitops, observability, pipeline, progressive-delivery, resources, security). The eighth, `dora`, uses `NAMESPACE="${NAMESPACE:-monitoring}"` for where Prometheus runs, which is platform infrastructure and should stay. So step 3 looks done; confirm each script's checks use `$NAMESPACE` everywhere with `grep -n 'fawkes' scripts/validate-golden-path-*.sh`.

Two checks still assume a Deployment and will fail on a Rollout: `validate-golden-path-gitops.sh:140` and `validate-golden-path-security.sh:84` run `kubectl get deployment python-fawkes-path`, but on AKS the workload is `rollout.argoproj.io/python-fawkes-path` and `deployments.apps "python-fawkes-path" not found`. This matters for #1909 (the weekly run).

## Objects the workload reads

- **Tekton tokens and the pipeline's ServiceAccount:** in `fawkes`; secrets follow #1797 and are not copied by hand.
- **ServiceMonitor gap:** `docs/DEPLOYMENT_STRATEGY.md:137` records that this ServiceMonitor never appeared in Prometheus targets and the cause was not found. Prometheus sets `serviceMonitorSelectorNilUsesHelmValues: false` (`platform/apps/prometheus/prometheus-application.yaml:309`), so it selects all ServiceMonitors; the cause is not a selector label. That is step 2's job, in the old namespace, before any move.
