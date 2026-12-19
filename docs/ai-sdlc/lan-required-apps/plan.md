# Plan: the LAN release gate requires a list of apps, not every app (#3150, option B)

Owner decision 2026-12-18: option B. Part of #2903 (task B in its body).

`scripts/lib/lan-required-apps.txt` holds platform core only. `scripts/check-lan-cluster.sh` and `tests/smoke/test_argocd.py` (through `REQUIRED_APPS_FILE`, set by `scripts/test-live-lan.sh`) both read it. A Degraded or missing required app fails the gate; any other unhealthy app is a warning naming it. Without the file (e.g. `make test-live` on AKS) every app is still required.

Golden paths are not on the list yet. They join once k3s-lan runs the current `platform/bootstrap/` and Chaos Mesh's socket path is set per cluster (#2903 tasks 1 and A).

## Verification Strategy

- `tests/bats/unit/test_check_lan_cluster.bats`: 9/9. New: required Degraded → 1, optional Degraded → 0 with a named warning (red first), required missing → 1 (red first), the repo list names only real Applications (red first).
- `tests/unit/test_argocd_required_apps.py`: 4 tests, red first (functions missing), green after.
- Read-only on k3s-lan (2026-12-18): `scripts/check-lan-cluster.sh` exits 0 and warns about `nodejs-fawkes-path`, `openbao-secrets` and `python-fawkes-path`.
- After merge: the nightly Release Gate (LAN k3s) reaches the smoke tests.
