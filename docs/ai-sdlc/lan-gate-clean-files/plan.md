# Plan: add the smoke files that held on k3s-lan to the LAN release gate

The first nightly LAN smoke report (2026-12-20, run 50653479901) ran every `tests/smoke` file on
`k3s-lan`. Backstage, ingress, logging and Postgres had no failures and no skips, so they join
`scripts/test-live-lan.sh` beside the cluster and Argo CD files.

## Verification Strategy

- `pytest tests/unit/test_lan_release_gate.py`: the gate names exactly these six files, and each exists.
- The next `Release Gate (LAN k3s)` run lists the four new files with no failures; its two Dex
  failures in `test_argocd.py` are already known and unchanged.
