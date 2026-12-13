# Plan: sync routes leave the event loop (#2929)

19 routes in `services/insights/app/main.py` and 9 in vsm (`app/main.py`, `integrations/focalboard.py`)
were `async def` while using the blocking SQLAlchemy `Session`. Each query stalled the event loop, so
one slow query held up `/health` and every other request. FastAPI runs a plain `def` route in a
thread pool, which is where a blocking session belongs.

Every handler that takes `Depends(get_db)` is now a plain `def`; nothing else in those functions
changed. In `focalboard.py` the four `_handle_card_*` helpers never awaited anything, so they are
plain `def` too and the five `await`s on them (four in the webhook, one inside `_handle_card_moved`)
are gone. Still `async`: `lifespan`, the metrics middleware, `root`, the two exception handlers,
`_fetch_focalboard_cards` (real `httpx` await) and `get_stage_column_mapping` (no session).

Untouched, per the boundaries: database pool settings, route paths, response models.

## Verification Strategy

```bash
(cd services/insights && uv run --no-project --python 3.13 --with-requirements requirements.txt --with-requirements requirements-dev.txt python -m pytest -q tests)
(cd services/vsm && uv run --no-project --python 3.13 --with-requirements requirements.txt --with-requirements requirements-dev.txt python -m pytest -q tests)
```

- Red first: `tests/test_handlers_do_not_block.py` (insights) and
  `tests/unit/test_handlers_do_not_block.py` (vsm) added, code untouched → `1 failed, 42 passed` and
  `1 failed, 30 passed`.
- After the change: `43 passed` and `31 passed`.
- No route that uses the session awaits anything real (checked with `grep -n await` on all three
  files), so the first stop rule did not fire. SQLite raised no threading error in either suite, so
  the second did not fire either.
