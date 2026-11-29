# Plan: no internals in space-metrics errors, and ship the fixed image

## Approach

500 responses carry a fixed message; the full error stays in the log. Then pin
the deployment to an image that has this and the Postgres time fix (#2466).

## Verification Strategy

- `pytest` in `services/space-metrics`: every route, with a failing database.
- The built image against Postgres 18: every endpoint returns 200, and with
  Postgres stopped no response contains database text.
