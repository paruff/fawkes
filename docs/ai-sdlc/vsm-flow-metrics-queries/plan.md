# Plan: flow metrics stop asking once per item (#2927)

`GET /api/v1/metrics` called `calculate_cycle_time` for every item that reached Production in the
period, and that helper loads all of the item's transitions — one query per item. Measured: 9
queries for 2 completed items, 27 for 20.

The cycle-time block now collects the completed item ids and reads every transition for all of them
in one ordered query, then computes `last - first` in hours per item. Items with fewer than two
transitions, or a zero cycle time, are still excluded. Two items per period cost the same two
queries as twenty. `calculate_cycle_time` stays for the transition handler, and the WIP and
throughput queries are untouched.

One behaviour changes, as the contract says it should: an item that reached Production twice in the
period used to be counted twice in the average; the ids now feed a dict keyed by item, so each item
counts once.

This branch is stacked on `fix/2926-vsm-insights-utc-columns`, the issue it is blocked by; rebase
onto `main` once that merges.

## Verification Strategy

```bash
cd services/vsm && uv run --no-project --python 3.13 \
  --with-requirements requirements.txt --with-requirements requirements-dev.txt \
  python -m pytest -q tests
```

- Red first: `tests/unit/test_flow_metrics_queries.py` (supplied unchanged) fails on `main` with
  `assert 27 == 9` — twenty completed items cost 27 queries against nine for two.
- After the change: `28 passed`, and the same test asserts the numbers are unchanged
  (`throughput == 20`, `cycle_time_avg == 10.5`, `cycle_time_p50 == 11.0`), so the stop rule about a
  different result for a once-completed item did not fire.
