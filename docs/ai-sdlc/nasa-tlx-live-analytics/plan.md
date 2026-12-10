# Plan: NASA-TLX analytics follow the assessments, live (#2925)

`GET /api/v1/nasa-tlx/analytics` computed aggregates into `nasa_tlx_aggregates` when none existed,
committed them, and never recalculated — so later assessments never appeared. `trends` read only
those rows, so it stayed empty until somebody opened analytics first. The window used
`max(1, current_week - weeks)` with the current year, so in January last year's weeks vanished. The
task-type stats ran one extra query per task type.

All three handlers now read `nasa_tlx_assessments` through one helper,
`_nasa_tlx_groups`: a single `GROUP BY` on task type and the ISO year/week
(`extract('isoyear')` with `extract('week')`, because PostgreSQL's `week` is ISO and `year` is not),
filtered by `submitted_at >= now - weeks`. Analytics maps each group straight to `NASATLXAnalytics`;
trends groups the same rows by task type; the task-type stats take one aggregate query with the five
dimensions in it, and pick the most demanding dimension in Python. No GET writes any more — the
`_generate_nasa_tlx_aggregates` helper is gone, while the `NASATLXAggregate` model and table stay for
`scripts/validate-nasa-tlx.py`. Response schemas, `submit_nasa_tlx`, the gauges and `models.py` are
untouched.

This branch is stacked on `fix/2924-survey-campaign-unique` (which the issue says blocks it); rebase
onto `main` once that chain merges.

## Verification Strategy

```bash
cd services/devex-survey-automation && uv run --no-project --python 3.13 \
  --with-requirements requirements.txt --with-requirements requirements-dev.txt \
  python -m pytest -q tests
```

- Red first, all four supplied tests fail on `main`: analytics frozen at `(1, 20.0)` instead of
  `(2, 30.0)`, trends empty (`not enough values to unpack`), the January window empty, and the
  task-type query count 4 instead of 1.
- After the change: `39 passed, 2 xfailed` (the known gap #2878). The window test pins the year
  boundary: `weeks=4` from 2026-01-08 reaches a 2025-12-20 assessment as ISO week 51 of 2025.
- Diff is 223 lines in `main.py` (75 insertions, 148 deletions), under the 300-line stop rule, and
  no response schema changed.
