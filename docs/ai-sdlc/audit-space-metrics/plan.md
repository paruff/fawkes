# Plan: SPACE metrics that do not mislead or expose

From the repository audit of 2026-11-28 (findings 6, 7 and 8).

## Approach

- Report true zeros; let database errors surface.
- Hide survey and pulse averages below `AGGREGATION_THRESHOLD`.
- Apply `time_range`, and reject unknown values.

## Verification Strategy

- `pytest` in `services/space-metrics` (Python 3.13) against a SQLite database.
