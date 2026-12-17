# Plan: prune old PipelineRuns and their disks (#3223)

Item 2 of #3223.

Each golden-path run gets its own 2Gi PVC from the pipeline's `volumeClaimTemplate`. Tekton makes the PipelineRun
the PVC's owner, so Kubernetes deletes the disk when the run is deleted. Nothing deleted runs, and on 2026-12-17
`fawkes` held about 45 such PVCs, some 16 days old, until they were deleted by hand.

## Change

`platform/apps/tekton/prune-runs.yaml` adds an hourly CronJob with its own ServiceAccount, a Role that can only
get, list and delete PipelineRuns in `fawkes`, and a ConfigMap with the selection rule. Runs are grouped by
`generateName`, or by their `tekton.dev/pipeline` label when they have none. In each group the newest 10 are kept.
A run that hasn't finished is never deleted, but it counts toward the 10.

It uses `alpine/k8s` 1.37.4 by digest, the same image as the sync check in #3224, and runs as user 65532.

## Verification Strategy

- `tests/unit/test_tekton_prune_runs.py` checks that the file is in the kustomization, that the CronJob runs one at
  a time and keeps 10, that it runs as non-root with the pinned image, that the Role only touches PipelineRuns, and
  runs the selection rule with `awk` on sample runs: the newest runs of each group are kept and a running run is
  never deleted. All six fail on main and pass on this branch.
- Not verified yet: that `alpine/k8s` runs kubectl as user 65532, and the deletion on a live cluster. After merge:
  `kubectl create job -n fawkes --from=cronjob/tekton-prune-runs prune-now`, then its log shows the count, and
  `kubectl get pipelinerun,pvc -n fawkes` shows at most 10 finished runs per group and no PVC without a run.

## How to revert

Revert the PR. Argo CD prunes the CronJob and its RBAC. Deleted runs and disks don't come back; they hold only
build workspaces, which a new run makes again.
