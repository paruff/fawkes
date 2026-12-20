# Plan: the security, resources and observability planes read the workload in staging

Traces to AC-BETA-01 and 04 (B3, goal #3053), epic #1805. Second PR of the namespace split the owner chose on 2026-12-16
(the first, #3162, moved the `gitops` and `progressive-delivery` planes).

These three planes mix the golden-path workload (`python-fawkes-path`, now in `staging` and `prod`) with platform
services that stay in `fawkes`. The workload reads take `WORKLOAD_NAMESPACE` (default `staging`); platform reads keep
`NAMESPACE`. `observability` reads only the workload, so its `NAMESPACE` becomes `WORKLOAD_NAMESPACE`. `security`
keeps `smart-alerting` in `fawkes`; `resources` keeps `dora-metrics` and `smart-alerting` in `fawkes`. The workflow is
not touched.

## Verification Strategy

- `tests/bats/unit/test_workload_namespace_mixed.bats` went red first (workload reads still went to `fawkes`) and is
  green: the workload is read in `staging`, the platform services in `fawkes`, and `WORKLOAD_NAMESPACE=prod` moves
  only the workload reads. The resources test was re-run against the unfixed script and fails there.
- Run read-only against live AKS from the repo root: `security` passes every workload check (cosign verifies the live
  image signature); `resources` passes. `observability` still reports no recent Tempo traces and no Prometheus series
  for `python-fawkes-path`; it fails the same way against the old `fawkes` copy, so it is not caused by this change,
  although `up{job=~".*python-fawkes-path.*"}` does return series for `staging`. It is tracked separately.
- After merge: the nightly `golden-path-verification` runs these planes against `staging`.
