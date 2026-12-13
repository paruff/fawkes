# mypy baseline: services/smart-alerting, and retiring the file (#2227)

Last directory in `.mypy-baseline` (`services/smart-alerting 24`), and then
the file itself, as the issue's "Done when" says.

Errors today: 15, in three shapes.

- `main.py` returns `list[dict]` from two routes annotated `list[AlertGroup]`.
  FastAPI already validates the return value against that annotation, so the
  annotation is true at runtime and only the static type was missing: wrap the
  dicts in `AlertGroup(...)`.
- `process_alerts` calls four module globals typed `X | None` without a guard.
  If startup failed, it raised `AttributeError` inside a background task, which
  a reviewer never sees. Return early with an error log instead.
- `correlation.py` gets `bytes` keys from Redis (the `f"alert_group:{id}"`
  key render flagged by `str-bytes-safe`), builds a `dict[str, object]` group,
  and accepts `Alert` models although it is typed `list[dict]`. Decode the ids
  once, annotate the group and the converted list, and type the parameter as
  what it really accepts.
- `routing.py` builds a context dict and a Slack payload whose values are
  heterogeneous, so mypy infers `object`. Annotate both.

With no directories left, `.mypy-baseline` is deleted and the hook's skip
branch goes with it: every service directory is checked from now on.

## Verification Strategy

- `mypy --ignore-missing-imports --explicit-package-bases services/smart-alerting/app/*.py`
  — before: 15 errors; after: `Success: no issues found in 5 source files`.
- `pre-commit run mypy --all-files` with the file deleted — every directory the
  hook finds is checked; no `is in .mypy-baseline ... skipped` line remains.
  Run on `main` after #3022 merges, since that PR carries the only other
  directory's fix and a branch cut before it still shows those 15 errors.
- `cd services/smart-alerting && pytest -q tests/unit` — 72 passed. The two
  changed behaviours are covered: `test_process_alerts.py` drives the pipeline,
  and `test_correlation.py` round-trips groups through the Redis mock (its key
  reads now go through the decoded ids).
