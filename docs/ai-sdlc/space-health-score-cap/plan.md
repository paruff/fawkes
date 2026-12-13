# Plan: cap the space-metrics health score at 100 (#2921)

`calculate_devex_health_score` scored the flow-state component as
`(flow_state_days / 5) * 100` with no cap, so the 6 and 7 days the survey accepts scored 120 and
140. The deployment-frequency and active-developer components in the same function already use
`min(100, ...)`; the flow-state one now does too. Scores for 0 to 5 days are unchanged.

## Verification Strategy

```bash
cd services/space-metrics && uv run --no-project --python 3.13 \
  --with-requirements requirements.txt --with-requirements requirements-dev.txt \
  python -m pytest -q tests
```

- Red first: with only the new `tests/test_health_score_range.py`, the 6-day and 7-day cases fail
  (`2 failed, 48 passed`) on `main`.
- After the one-line change: `50 passed`. The 0, 3 and 5-day cases were already passing and still
  are, so no existing assertion moved.
