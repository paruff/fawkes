# Plan: remove the unused Prometheus MVP values

Follow-up to PR #2485.

## Approach

`platform/apps/prometheus/values-mvp.yaml` keeps 7 days of data, so the 30-day
DORA rules would be wrong with it. No script or manifest uses it. Delete it and
its README row.

## Verification Strategy

- `grep -rn values-mvp platform/apps/prometheus scripts infra` finds nothing.
- `pre-commit run --all-files` passes.
