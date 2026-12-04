# Plan: remove the scaffold-check golden path

Traces to paruff/fawkes#2632 and #2636. `scaffold-check-fawkes-path` (onboarded in

# 2354) deploys from `paruff/scaffold-check-fawkes-path-gitops`, a private repo

ArgoCD has no credential for, so its Application sits at `Unknown`
(`Repository not found`) and keeps AT-E1-002 at 24/25. It is a scaffold smoke
test, not a user service; the ApplicationSet prunes the Application once its
`config.yaml` is gone.

## Verification Strategy

- Red (observed): `kubectl get app -n argocd scaffold-check-fawkes-path` is
  `Unknown` with a ComparisonError.
- Green after merge: the Application is gone, `golden-paths` stays Synced, and
  `make validate-plane-gitops` shows every remaining Application Synced.
- `python-fawkes-path` and `java-fawkes-path` are untouched and stay Healthy.
