# Hand `python-fawkes-path` from `path-based-applications` to `golden-paths`

Part of #2300 (goal #2352). Run by the owner: `platform/bootstrap/` is applied by hand and does not self-heal (KL-14).

**Status: steps 1-3 observed on AKS (2026-12-01, ArgoCD v3.6.3); steps 4-5 not yet recorded.** Observed: the new set does **not** adopt an Application another set owns. It reports `UpdateApplicationError: Object argocd/python-fawkes-path is already owned by another ApplicationSet controller path-based-applications` and the Application stays with the old set, pods untouched. So step 4 is required, not a fallback.

## Why order matters

Deleting an Application the old set generated deletes its workloads (`prune: true`, foreground propagation). The new set must take over the same Application name without that happening.

## Before

- #1858's evidence run is finished and recorded.
- The `golden-paths` PR and `python-fawkes-path-gitops` AnalysisTemplate PR are merged.
- Note the pod start times:

  ```bash
  kubectl get application python-fawkes-path -n argocd
  kubectl get pods -n fawkes -l app.kubernetes.io/part-of=fawkes -o wide
  ```

## Steps

1. Stop the old set from deleting on its own. Its `applicationsSync: create-update` already forbids deletion, so removing the two entries from `path-based-applications` leaves the Applications in place. Confirm in the live object:

   ```bash
   kubectl get applicationset path-based-applications -n argocd -o jsonpath='{.spec.syncPolicy}'
   ```

   If it is not `create-update`, stop and fix that first (`preserveResourcesOnDeletion: true` is the fallback).
2. Apply the project, then the new set, then the trimmed old set:

   ```bash
   kubectl apply -f platform/bootstrap/project-golden-paths.yaml
   kubectl apply -f platform/bootstrap/golden-paths-applicationset.yaml
   kubectl apply -f platform/bootstrap/path-based-applications.yaml
   ```

3. Check ownership. Expect it **not** to move (see Status); the `golden-paths` ApplicationSet shows `ErrorOccurred` until step 4:

   ```bash
   kubectl get application python-fawkes-path -n argocd -o jsonpath='{.metadata.ownerReferences[*].name}{"\n"}{.spec.project}{"\n"}'
   kubectl get application python-fawkes-path -n argocd
   kubectl get pods -n fawkes -o wide
   ```

   After step 4 expect: owner `golden-paths`, project `golden-paths`, Synced and Healthy, pod start times older than the cut-over.
4. Delete only the Application object with `--cascade=orphan`, never the workloads, and let `golden-paths` recreate it:

   ```bash
   kubectl delete application python-fawkes-path -n argocd --cascade=orphan
   ```

   Then repeat step 3. Retire `python-fawkes-path-analysis-template` the same way; the template now ships from the `-gitops` repo.
5. Prove the project fences: a sync into any namespace other than `fawkes` is refused. Paste the refusal in #2300.

## Rollback

Re-apply the previous `path-based-applications.yaml` from `main` before the merge and delete the new set with `kubectl delete applicationset golden-paths -n argocd --cascade=orphan`.
