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

## Follow-up to #2461 (PR #2485)

- Lead time adds the starting value of a series born inside the window.
- Retention is 35 days; outage age has no DORA performance bands.
- The `promtool-test-rules` hook runs the rule tests in CI's Platform layer.

Verification: `pre-commit run promtool-test-rules --all-files` covers a single
run, runs older than 30 days and a scrape gap at the window start.
