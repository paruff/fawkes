# Plan: one campaign per type, period and year (#2924)

`distribute_survey` checked for an existing campaign and then inserted one, and `SurveyCampaign` had
no uniqueness, so twelve parallel calls created twelve campaigns and messaged everyone twelve times.

`SurveyCampaign` now declares `UniqueConstraint("type", "period", "year")`, and the insert's
`session.flush()` is wrapped in `try/except IntegrityError` that raises the same 400 the pre-check
raises. The flush happens before any message is sent, so the losing calls message nobody. Catch and
recipient selection are otherwise untouched.

`create_all` does not add a constraint to a table that already exists, so a deployed database would
keep its old shape. This service lives in `platform/apps-deferred` and is not deployed, and no
migration is included — as the contract says.

This branch is stacked on `fix/2923-survey-submit-once` because the issue is blocked by #2923;
rebase onto `main` once that merges.

## Verification Strategy

```bash
cd services/devex-survey-automation && uv run --no-project --python 3.13 \
  --with-requirements requirements.txt --with-requirements requirements-dev.txt \
  python -m pytest -q tests
```

- Red first: `tests/acceptance/test_distribute_once.py` (supplied unchanged) fails on `main` —
  twelve parallel calls all return 200 (`At index 1 diff: 200 != 400`).
- After the fix: `35 passed, 2 xfailed` (the two xfails are the known gap #2878). The test also
  asserts each address received at most one message.
- Docker was available, so the stop rule about a missing Docker did not fire; no deployed database
  exists for this service, so the duplicate-campaign stop rule cannot fire either.
