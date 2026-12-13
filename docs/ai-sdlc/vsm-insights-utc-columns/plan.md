# Plan: vsm and insights store naive UTC (#2926)

Both services declare plain `DateTime` columns — `TIMESTAMP WITHOUT TIME ZONE` in the migrations —
while `utcnow()` returns an aware datetime. PostgreSQL converts an aware value using the session
time zone before dropping the zone, so on a server that is not set to UTC every stored time was off
by the offset. `services/vsm/app/main.py` also passes aware values straight in.

Each `models.py` now carries the `UtcDateTime` decorator copied from devex-survey-automation (services
cannot import from each other; `services/common/` is out of bounds), and every `Column(DateTime, ...)`
declaration uses it. The decorator binds aware values as naive UTC and leaves naive ones alone. No
migration: the column type does not change. Response format is unchanged, since reads were always
naive and stay so.

## Verification Strategy

```bash
(cd services/vsm && uv run --no-project --python 3.13 --with-requirements requirements.txt \
  --with-requirements requirements-dev.txt python -m pytest -q tests)
(cd services/insights && ... python -m pytest -q tests)
```

- Red first: the two supplied tests fail on `main` — `work_items.created_at passes aware datetimes to
  the driver` (vsm) and `insights.created_at ...` (insights), so at least one column had no
  conversion.
- After the change: `27 passed` (vsm) and `40 passed` (insights).
- The tests assert the conversion on every `DateTime` column in `Base.metadata` (and that there are
  at least five), so a new column added without the decorator fails.
- No stop rule fired: no migration needed, and no existing test compared a stored time with an aware
  one.
