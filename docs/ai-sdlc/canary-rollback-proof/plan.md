# Plan: prove the canary rolls back on a failed smoke test

Traces to epic #1805, checklist item "at least one service deploys via canary or blue/green with automated rollback on
a failed smoke test" (the epic body; not an AC-BETA criterion). **This is a plan only. Nothing is deployed until the
owner says go**, because the test makes `staging` briefly Degraded on a shared cluster.

## What already exists

`python-fawkes-path` runs as an Argo Rollout in `staging` and `prod` (overlays `beta` and `prod`). Its canary steps are
`setWeight: 50`, then the `python-fawkes-path-smoke-test` AnalysisTemplate, then a 60 s pause, then `setWeight: 100`. The
smoke test is a curl Job with `failureLimit: 0` against `/ /health` on the canary Service. A failed analysis aborts the
Rollout, and Argo Rollouts scales the canary down and keeps the stable ReplicaSet serving. That abort has never been
exercised on purpose: today the Rollout is Healthy with an empty rollback history.

## Method (no bad image needed)

1. Open a PR in `paruff/python-fawkes-path-gitops` that, in the **beta overlay only**, patches the smoke-test `paths`
   argument to `/ /health /__rollback_probe__` (the app returns 404 for it) and bumps a pod-template annotation so the
   Rollout creates a new revision. Argo CD syncs it to `staging` on merge.
2. The Rollout reaches 50 %, the AnalysisRun runs the smoke test, the probe path returns 404, the Job exits 1, the
   AnalysisRun fails and the Rollout aborts. The stable ReplicaSet keeps serving throughout.
3. Collect the evidence (below), then open a revert PR in the same repo and merge it. The Application returns to
   Healthy; the aborted revision is not retried.

## Verification Strategy

- Before: `kubectl get rollout python-fawkes-path -n staging` Healthy, 2/2, and the pod hash recorded.
- During: the AnalysisRun for the revision ends `Failed`, with the smoke-test Job log showing `GET /__rollback_probe__ ->
  404` and `smoke test failed`. `kubectl get rollout -o jsonpath='{.status.abort}'` is `true` and the phase is
  `Degraded`.
- Safety evidence: the stable pods are the same two pods as before (same hash, no restart), the canary pod is gone, and
  `golden-path-verification` (progressive-delivery plane) is not run inside the window.
- After the revert merges: the Rollout is Healthy again, the Application Synced and Healthy, and the next nightly
  `golden-path-verification` is green.

## Side effects the owner should expect

- `staging` is Degraded for a few minutes, so `ArgoCDAppDegraded` fires, and the incident-based Change Failure Rate on
  the DORA board may tick up by one. That is the metric working, not a fault; the PR will say so.
- Two PRs in `python-fawkes-path-gitops` (probe, revert), both human-reviewed. The agent merges neither.
- Not done on `prod`: only `staging` is touched.

## Open questions for the owner

- Run it now, or in a window of your choosing (a night when no one is watching the dashboard)?
- Python only, or also Java and JavaScript later?
