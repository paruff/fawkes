# Plan: database health checks under SQLAlchemy 2

Issue #2370: `session.execute("SELECT 1")` in
`services/vsm/scripts/load-stages.py` is a raw SQL string, which
SQLAlchemy 2 rejects, so the connection probe always failed.

## Approach

Import `text` from `sqlalchemy` and wrap the probe as
`session.execute(text("SELECT 1"))`, matching the pattern already used in
`fawkes_common.database`, `discovery-metrics`, `insights`, and
`devex-survey-automation`. No other raw-string `session.execute()` calls
remain in the repo.

## Verification Strategy

- `pre-commit run --files services/vsm/scripts/load-stages.py` passes.
- `pytest tests/unit/` passes (267 tests) and
  `pytest services/common/tests/test_database.py` passes.
- AST/grep check: no `session.execute("<raw string>")` instances remain.
- CI green on PR #2575, including the Artifact Chain check.
