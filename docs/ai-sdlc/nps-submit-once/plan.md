# Plan: one NPS response per token (#2922)

`submit_survey_response` read `responded`, inserted the response, then set `responded = TRUE`
without checking it again. Two requests could both read `FALSE`, both insert, and the NPS counted
that person twice.

The link is now claimed inside the existing transaction:
`UPDATE survey_links SET responded = TRUE, updated_at = CURRENT_TIMESTAMP WHERE token = $1 AND
responded = FALSE RETURNING user_id`. Only when a row comes back does the insert run, using the
user id the claim returned; the later unconditional `UPDATE` is gone. A losing request gets the
same 400 "Survey already completed", and the transaction keeps a failed insert from leaving the
link claimed. The earlier read stays as a fast path (404 unknown token, 400 already completed) —
it is no longer the guard.

## Verification Strategy

```bash
cd services/nps && uv run --no-project --python 3.13 \
  --with-requirements requirements.txt --with-requirements requirements-dev.txt \
  python -m pytest -q tests
```

- Red first: `tests/unit/test_submit_once.py` (supplied unchanged) fails on `main` with
  `assert 200 == 400` and `conn.inserted` true — the raced claim was ignored.
- After the fix: `26 passed`.
- The fake connection asserts the claim's SQL itself, so a revert to the read-then-update shape
  fails the test even if the status code happened to match.
