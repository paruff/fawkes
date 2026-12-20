# Plan: nightly report of every smoke file on the LAN k3s

The LAN release gate (`scripts/test-live-lan.sh`) runs 2 of the 13 `tests/smoke` files, so nothing
shows which of the others hold on k3s. A nightly, non-gating job on the NAS runner runs all of them
against `k3s-lan` and writes a per-file passed/failed/skipped table, so files can join the gate one by one.

## Verification Strategy

- `pytest tests/unit/test_lan_smoke_report.py`: test failures report and exit 0; a run that tested
  nothing (pytest exit 2-5, or no results) fails; per-file counts; schedule/dispatch only on `fawkes-lan`.
- After merge, one `workflow_dispatch` run of `LAN Smoke Report` shows the table in its job summary.
