# mypy baseline: services/space-metrics — plan (#2227)

First directory of the #2227 burn-down: `services/space-metrics`, listed in
`.mypy-baseline` with 42 errors from 2026-10-07. The 42 had dropped to 11 by
this session; those 11 are two patterns:

- five models inherit from `Base = declarative_base()`, which mypy reads as a
  variable, not a type (`[valid-type]` + `Invalid base class` per model = 10
  errors). Switch to the SQLAlchemy 2.0 `class Base(DeclarativeBase)`, which
  `services/insights` and `services/vsm` already use.
- `activity_components` in `metrics.py` is inferred `list[int]` from its first
  append (a developer count), then receives the float adoption rate. Annotate
  it `list[float]`.

Then delete the directory's line from `.mypy-baseline` so the hook checks it
from now on. No other directory's line moves, and the hook's settings are
untouched.

## Verification Strategy

- `mypy --ignore-missing-imports --explicit-package-bases services/space-metrics/app/*.py`
  — before: 11 errors; after: `Success: no issues found in 7 source files`.
- `pre-commit run mypy --all-files` — the hook must pass with the baseline line
  gone, proving the directory is now guarded rather than skipped.
- `cd services/space-metrics && pytest -q` (requirements + requirements-dev in
  a throwaway venv) — 69 passed. The model base class is a real runtime object,
  so the service's own tests are the regression test for the `DeclarativeBase`
  swap; `sum(activity_components)` stays correct because both branches are
  numeric.
