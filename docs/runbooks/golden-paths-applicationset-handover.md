# Hand `python-fawkes-path` from `path-based-applications` to `golden-paths`

Part of #2300 (goal #2352). Run by the owner: `platform/bootstrap/` is applied by hand and does not self-heal (KL-14).

**Status: run once on AKS (2026-12-01, ArgoCD v3.6.3).** Ownership moved to `golden-paths` (Synced, Healthy), the project fence refused a sync to another namespace, and the AnalysisTemplate arrived from the -gitops repo. **But the pods were recreated** (age 61s after the cut-over): `kubectl delete --cascade=orphan` only skips Kubernetes garbage collection, and the Application carried Argo's `resources-finalizer.argocd.argoproj.io`, so Argo deleted the Rollout and pods itself. Remove the finalizer first (step 4). Observed: the new set does **not** adopt an Application another set owns. It reports `UpdateApplicationError: Object argocd/python-fawkes-path is already owned by another ApplicationSet controller path-based-applications` and the Application stays with the old set, pods untouched. So step 4 is required, not a fallback.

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
   kubectl apply -f platform/bootstrap/project-golden-paths-staging.yaml -f platform/bootstrap/project-golden-paths-prod.yaml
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
4. Drop the Application's finalizer, then delete only the Application object, and let `golden-paths` recreate it. Without the first command Argo deletes the workloads (observed 2026-12-01):

   ```bash
   kubectl patch application python-fawkes-path -n argocd --type merge -p '{"metadata":{"finalizers":null}}'
   kubectl delete application python-fawkes-path -n argocd
   ```

   Then repeat step 3. Retire `python-fawkes-path-analysis-template` the same way (patch the finalizer first); the template now ships from the `-gitops` repo.
5. Prove the project fences. Observed: patching the destination namespace to `default` is accepted by the API, then Argo sets `InvalidSpecError: application destination server 'https://kubernetes.default.svc' and namespace 'default' do not match any of the allowed destinations in project 'golden-paths'`, and the ApplicationSet restores `fawkes`.

## Rollback

Re-apply the previous `path-based-applications.yaml` from `main` before the merge and delete the new set with `kubectl delete applicationset golden-paths -n argocd --cascade=orphan`.
