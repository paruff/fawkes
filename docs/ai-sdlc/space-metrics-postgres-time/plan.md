# Plan: space-metrics works against Postgres

Found while building the image for audit findings 6 to 8.

## Approach

Convert aware datetimes to naive UTC in one column type; the schema is unchanged.

## Verification Strategy

- `pytest` in `services/space-metrics`.
- The built image against a real Postgres 18: every endpoint returns 200. SQLite
  accepts aware values, so only this catches the fault.
