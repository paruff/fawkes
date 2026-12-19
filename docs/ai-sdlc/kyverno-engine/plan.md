# Plan: deploy the Kyverno engine on every cluster (#3058, task 4)

Traces to #3058 (Beta B6a). Owner decision 2026-12-18: deploy Kyverno through Argo CD (D1 = A in
`docs/ai-sdlc/signed-image-admission/plan.md`, PR #3256); the new Application is approved.

This PR adds `platform/apps/kyverno/kyverno-application.yaml` (chart 3.9.2, Kyverno v1.19.2, already in the
repo) to the `platform-applications` ApplicationSet. **Engine only.** `platform/policies/` holds Enforce rules
and namespace generate policies still being fixed in #3250; switching them on with the engine could block
workloads or cut namespaces off the network. They follow in their own PR, in Audit, after #3250.

Not in scope: the `verifyImages` policy (tasks 5 to 7 of the #3058 plan), `kyverno-policies-application.yaml`.

## Apply step (owner)

`platform/bootstrap/` is applied by hand (the reconcile job is not deployed). Read-only `kubectl diff` on
`fawkes-dev-aks` (2026-12-18) shows the live `platform-applications` ApplicationSet is behind `main`, so applying
this file also brings: the ADR-044 `fawkesRevision` matrix (value `HEAD`, no change in what syncs) and the
`external-secrets-operator` entry, which adopts the hand-created Application of the same chart (2.15.0),
version and namespace.

## Verification Strategy

- `tests/unit/test_kyverno_engine.py` (5 tests): the engine is in the generator list (red before this change),
  the policies Application is not, the chart is pinned to 3.9.2, every controller has limits, and Kyverno's
  webhooks skip `kube-system` and `kyverno`.
- `kubectl kustomize platform/bootstrap` renders; `scripts/render-all-applications.sh`: 26 sources, 0 failed.
- After the owner applies, on `fawkes-dev-aks`: Application `kyverno` Synced and Healthy; every pod in `kyverno`
  Ready; `kubectl get crd clusterpolicies.kyverno.io` exists; every other Application still Synced and Healthy.
