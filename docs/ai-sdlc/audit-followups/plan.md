# Plan: finish two narrow audit fixes

Follow-up to the repository audit of 2026-11-28 (findings 5 and 10).

## Approach

- Publish open outage age as `dora:outage_age_hours:*`. uFawkesObs records real
  recovery times as `dora:fdrt_hours:*`, so fawkes must not use that name.
- `ignite.sh --access` prints how to read each password, not the password.

## Verification Strategy

- `pytest tests/unit/test_dora_rules_and_dashboards.py`.
- `bats tests/bats/unit/test_ignite_safety.bats`.
