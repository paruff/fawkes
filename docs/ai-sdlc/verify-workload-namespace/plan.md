# Plan: golden-path planes verify the workload in staging, not fawkes

Traces to AC-BETA-01 and 04 (B3, goal #3053) (production environment), epic #1805. The owner chose on 2026-12-16 to split the
namespaces: the planes that check the `python-fawkes-path` Rollout move to `staging`, the platform planes (Backstage,
Tekton) stay on `fawkes`.

The workload now runs in `staging` and `prod`; the `fawkes` copy is the old deployment that will be removed. The
`gitops` and `progressive-delivery` planes only check that workload, so they take `WORKLOAD_NAMESPACE` (default
`staging`) and the `gitops` plane reads the per-environment Application `python-fawkes-path-<namespace>`. The
workflow is not touched: it sets no namespace, so the new default applies. The `security`, `resources` and
`observability` planes also read the workload and move in a follow-up PR; each mixes in platform checks and needs a
closer read.

## Verification Strategy

- `tests/bats/unit/test_workload_namespace.bats` went red first (four failures: default was `fawkes`, Application name
  was fixed) and is green. The existing gitops and delivery bats tests and the planes-in-workflow tests stay green.
- Both planes run read-only against the live AKS `staging` workload: `progressive-delivery` passes (Rollout exists,
  canary strategy, analysis template, Healthy, 2/2 ready); `gitops` passes (Application Synced and Healthy, auto-sync
  and self-heal, live image matches Git HEAD, 2/2 pods).
- After merge: the nightly `golden-path-verification` run shows both planes green against `staging`.
