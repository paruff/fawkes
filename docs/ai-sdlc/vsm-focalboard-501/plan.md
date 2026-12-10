# Plan: Focalboard sync stops claiming success (#2928)

`POST /api/v1/focalboard/sync` called `_fetch_focalboard_cards`, which returns `[]`, then answered
200 with `status: completed`; `GET /work-items/{id}/sync-to-focalboard` only logged and answered
`status: success`. Nothing synced either way.

Both routes now raise `HTTPException(501)` and say which part is missing. The work-item route is a
`POST` because it writes; the board route keeps its shape and its request model. The webhook,
`_handle_card_*` and `/stages/mapping` are untouched. The two existing tests that pinned the old
behaviour (`test_sync_board_endpoint`, `test_sync_work_item_to_focalboard`) now expect 501, and
`README.md` / `FOCALBOARD_INTEGRATION.md` describe the routes as they now behave.

`docs/API_SURFACE.md:55` still lists the board sync route as "Trigger manual sync with Focalboard
board". It is outside this issue's boundaries, so it is left alone and noted here.

The issue names #2927 as blocking, but that change is in `app/main.py` and this one is in
`integrations/focalboard.py` and two docs, with no overlap. Stacked on it the branch counted 473
lines against `main`, over the 400-line gate, so it is cut from `main` and merges after #2949.

## Verification Strategy

```bash
cd services/vsm && uv run --no-project --python 3.13 \
  --with-requirements requirements.txt --with-requirements requirements-dev.txt \
  python -m pytest -q tests
```

- Red first: `tests/unit/test_focalboard_not_implemented.py` (supplied unchanged) fails on `main`
  with `assert 200 == 501` for the board route and `assert 405 == 501` for the work-item route —
  the GET-only route rejects the POST the test sends.
- After the change: `30 passed`.
- Stop rule checked: `grep -rn 'focalboard/sync\|sync-to-focalboard'` outside `services/vsm` finds
  only the prose line in `docs/API_SURFACE.md`, no caller relying on a 200.
