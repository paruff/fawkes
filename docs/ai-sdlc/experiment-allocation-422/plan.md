# Plan: invalid allocations are a 422 (#2722 item 1)

`POST /api/v1/experiments` handed `manager.create_experiment` straight to the caller, so the
manager's `ValueError` ("Variant allocations must sum to 1.0") escaped as a 500.

`create_experiment` now catches `ValueError` around that one call and returns 422 carrying the
manager's message. The manager keeps raising it; nothing is stored, because the error is raised
before the database write. `grep "raise ValueError" services/experimentation/app/experiment_manager.py`
shows that allocation check is the only one, so the handler cannot misattribute another error.

Item 2 of #2722 (assign returning `variant: null`) is a separate PR and is not part of this one.

## Verification Strategy

```bash
cd services/experimentation && uv run --no-project --python 3.13 \
  --with-requirements requirements.txt --with-requirements requirements-dev.txt \
  python -m pytest -q tests
```

- Red first: `tests/unit/test_allocation_validation.py` (supplied unchanged) fails on `main` with
  `ValueError: Variant allocations must sum to 1.0 (got 0.7)` escaping the request.
- After the fix: `65 passed` — the 422 with "sum to 1" in the body, and `total == 0` afterwards.
