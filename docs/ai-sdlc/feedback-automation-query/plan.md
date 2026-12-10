# Plan: fix the feedback automation filter and its query (#2920)

`automate_validated_feedback` built `AND rating <= $n` for a parameter documented as "Minimum
rating filter", so `min_rating=4` over ratings 1–5 processed four items instead of two. It also ran
`SELECT *`, pulling the `screenshot BYTEA` column (up to 5 MB a row, `limit` up to 100) into a
512Mi pod only to pass `screenshot_data=None`.

Two changes, both inside that function: the comparison becomes `>=`, and the select lists exactly
the ten columns the loop reads (`id, rating, category, comment, email, page_url,
sentiment_compound, feedback_type, browser_info, user_agent`). Nothing else moves — response shape,
duplicate skipping, issue creation and notifications are unchanged.

## Verification Strategy

```bash
cd services/feedback && uv run --no-project --python 3.13 \
  --with-requirements requirements.txt --with-requirements requirements-dev.txt \
  python -m pytest -q tests
```

- Red first: the two supplied acceptance tests fail on `main` —
  `AssertionError: {"processed":4,...} assert 4 == 2` and `assert ([{... 'comment' ...}] and False)`
  (the spy sees `screenshot` among the loaded columns).
- After the fix: `93 passed` (Docker-backed PostgreSQL via testcontainers; the whole suite, not just
  the new file).
