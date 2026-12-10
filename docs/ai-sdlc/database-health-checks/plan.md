# Plan: three database health checks report the truth and log why (#2370)

Three checks still hid the reason they failed:

- `services/common/fawkes_common/health.py` passed a raw string to `conn.execute`. SQLAlchemy 2
  rejects it, so `check_database` could never return healthy. It now sends `text("SELECT 1")`; the
  failure message was already returned, not swallowed.
- `services/insights/app/database.py` caught every exception and returned `False` without a word.
- `services/discovery-metrics/app/database.py` told the operator with `print`.

The latter two now call `logger.exception("Database connection check failed")` and still return
`False`. `services/devex-survey-automation` and `services/vsm/scripts/load-stages.py` were already
correct and are untouched.

## Verification Strategy

```bash
(cd services/common && uv run --no-project --python 3.13 --with-requirements requirements.txt \
  --with-requirements requirements-dev.txt python -m pytest -q tests)
(cd services/insights && ... python -m pytest -q tests)
(cd services/discovery-metrics && ... python -m pytest -q tests)
```

- Red first, the three supplied tests: `common` fails because the fake engine refuses a raw string;
  `insights` and `discovery-metrics` fail because nothing is logged at ERROR for an unreachable
  SQLite file.
- After the fix: `17 passed`, `41 passed`, `13 passed`.
- `services/common` needs no new dependency (SQLAlchemy was already a requirement).
