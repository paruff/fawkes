# Plan: unit tests for smart-alerting suppression rules

Second half of raising `services/smart-alerting` above the lowest row of the per-service coverage table (43%).
`app/suppression.py` decides which alert groups are held back (maintenance windows, known issues, flapping,
cascades, quiet hours) and had 14% coverage and no unit tests. A wrong rule here silences a real page.

Change: `tests/unit/test_suppression.py`, 25 tests. Redis is fakeredis (already a dev dependency). Every rule is
built so the result never depends on the clock: always-open or long-closed cron windows, all-hours or no-hours
lists, expiry dates in 2020 and 2999. Covers rule dispatch and reasons, disabled rules, first match wins,
service and severity filters, expired known issues, bad patterns and dates not raising, flapping counted per
grouping key, cascades that quiet only dependents while the root cause is active, rule add/update/delete, and
loading from YAML (a broken file does not stop the rest; a missing directory is created with disabled examples).

Not changed here: `suppression.py` itself, and the routing tests (separate PR, same service).

## Verification Strategy

- `app/suppression.py` goes from 14% to 99%; the service total (CI table flags, `--cov=.`) from 43% to 66%
  with this PR alone.
- All 37 tests in the service pass under its own requirements on Python 3.13.
- `ruff check` and `ruff format --check` pass.
- Known limit: the maintenance-window "closed" case uses a yearly cron (1 January 00:00) and would misjudge
  only inside the first minute of a year.
