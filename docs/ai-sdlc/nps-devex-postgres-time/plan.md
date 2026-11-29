# Plan: nps and devex-survey-automation work against Postgres

The same fault as space-metrics (#2466): timezone-aware datetimes sent to
naive columns through asyncpg.

## Approach

Convert to naive UTC where the values enter the database; the schema is
unchanged. Pin `greenlet`, which the devex async engine needs on Python 3.13.

## Verification Strategy

- `pytest` in both services.
- Each full flow against Postgres 18 (create a link or distribute, view,
  submit, read metrics).
