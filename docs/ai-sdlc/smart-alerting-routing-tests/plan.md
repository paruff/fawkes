# Plan: unit tests for smart-alerting alert routing

`services/smart-alerting` is the weakest service in the per-service coverage table (43%). `app/routing.py`
decides who is paged or messaged for an alert group and had 12% coverage and no unit tests.

Change: `tests/unit/test_routing.py`, 26 tests against a recording fake HTTP client (no network): severity
thresholds at each boundary, which channels each severity reaches, unconfigured channels skipped, a rejecting or
throwing channel not stopping the others, owner lookup (deduplication, lookup failures), runbooks in messages,
the PagerDuty payload, and message formatting.

Not changed here: `routing.py` itself (the tests pass against current behaviour), and `suppression.py`
(its tests follow in a separate PR to stay under the 400-line gate).

## Verification Strategy

- `app/routing.py` goes from 12% to 94% statement coverage; the service total (the CI table's own flags, `--cov=.`) from 43% to 63%.
- The tests can fail: changing the P0 threshold from 8.0 to 9.0 fails `test_severity_thresholds[8.0-P0]`.
  (Mutation checks need `__pycache__` cleared afterwards; a same-size edit left stale bytecode that briefly
  failed a later run.)
- `ruff check` and `ruff format --check` pass; the whole service suite passes under its own requirements
  with Python 3.13.
