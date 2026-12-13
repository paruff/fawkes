# Plan: the DevEx plane reports TechDocs and pipeline status (#1950)

Issue: #1950. Epic #1805, criterion 5: a service's catalog entry, pipeline status and TechDocs are
viewable through Backstage.

## Approach

`scripts/validate-golden-path-devex.sh` keeps its three core checks and adds two:

- **TechDocs Viewable.** If the catalog entry has `backstage.io/techdocs-ref`, the check fetches
  the TechDocs `index.html` through Backstage. 200 passes, and any other answer fails, except
  401/403, which means the plane's token can't read TechDocs. With no annotation the check is
  PENDING.
- **Pipeline Status Viewable.** Always PENDING until a CI/CD plugin exists in Backstage (#1949).
  It is reported, never skipped.

A PENDING result counts in the report's total, so `docs/PLATFORM_STATUS.md` shows the plane as
partial, not green, without failing the nightly that verifies Alpha. `DEVEX_PORTAL_GATE=1` turns
PENDING into a failure, for when Beta's portal work is done.

## Verification Strategy

- `pytest tests/unit/test_devex_plane_portal_checks.py` runs the script against stub `kubectl`,
  `gh` and `curl`. It failed before the change and covers: no annotation, the gate, 200, 404/500
  and 401/403.
- Run on `fawkes-dev-aks` on 2026-12-08: 3 passed, 2 pending (no `techdocs-ref` on
  `python-fawkes-path`, no pipeline-status plugin), and the plane did not fail.
- Done when both checks pass on the cluster and the nightly sets `DEVEX_PORTAL_GATE=1`.
