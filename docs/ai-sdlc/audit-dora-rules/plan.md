# Plan: DORA rules that match their names

From the repository audit of 2026-11-28 (finding 5). Behaviour tests in CI
are tracked in #2440.

## Approach

- Lead time reads `increase(...[30d])`, not buckets since Tekton started.
- `dora:fdrt_hours:p50_30d` keeps its name (shared with uFawkesObs) but is
  labelled "current outage age" everywhere people read it.

## Verification Strategy

- `pytest tests/unit/test_dora_rules_and_dashboards.py`.
- `promtool test rules` (Docker): old slow builds do not affect the 30-day value.
