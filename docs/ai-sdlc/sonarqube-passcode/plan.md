# Plan: SonarQube's monitoring passcode is generated per cluster (#3052, task 2)

Traces to #3052 (Beta B1; "no committed password or passcode left in `platform/`") and its Goal 2 plan
(`docs/ai-sdlc/aks-sign-in/plan.md`, PR #3256), approved by the owner on 2026-12-18.

`platform/apps/sonarqube-application.yaml` committed `monitoringPasscode`. SonarQube is not deployed on
`fawkes-dev-aks` or `k3s-lan` (no `sonarqube` Application on either, read 2026-12-18), so the value was never live
and needs no rotation on a cluster. It is still in Git history, so it must never be reused.

Change, following the Grafana admin pattern (#1804): the chart reads the passcode from Secret
`fawkes/sonarqube-monitoring`, key `passcode` (`monitoringPasscodeSecretName`/`monitoringPasscodeSecretKey`,
chart 2026.5.1007). `scripts/store-secrets.sh` generates it once per cluster (24 random bytes, hex) and keeps an
existing value. An ExternalSecret in `platform/apps/openbao-secrets/` syncs it from OpenBao.

## Order of operations

The new ExternalSecret can't sync until the value exists in OpenBao. Until then `openbao-secrets` shows Degraded,
which fails the k3s-lan release gate. Right after merge, run `scripts/store-secrets.sh` against each cluster
(isolated kubeconfig for `k3s-lan`). It is safe to re-run and only adds the missing value.

## Verification Strategy

- `tests/unit/test_sonarqube_passcode.py` (3 tests, red first): no `monitoringPasscode` in the values; the chart is
  pointed at `sonarqube-monitoring`/`passcode`; `store-secrets.sh` generates it and an ExternalSecret syncs it.
- `tests/bats/unit/test_store_secrets.bats`: 8/8. The count of generated secrets goes from 17 to 18, and a new check
  that the passcode is 48 hex characters.
- `kubectl kustomize platform/apps/openbao-secrets` renders; `git grep` finds the old value nowhere in the tree.
- After merge and `store-secrets.sh` on each cluster: ExternalSecret `fawkes/sonarqube-monitoring` is
  `SecretSynced`, and `openbao-secrets` is Synced and Healthy on `fawkes-dev-aks` and `k3s-lan`.
