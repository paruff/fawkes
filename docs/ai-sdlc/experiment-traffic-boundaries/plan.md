# Plan: a zero traffic share admits nobody (#2988)

`assign_variant` rejected a user when `traffic_hash > traffic_allocation`. The hash runs 0.0 to
0.9999, so the one user in 10,000 who hashes to exactly 0.0 got into an experiment with a share of
0. `_select_variant` had the mirror fault: `user_hash <= cumulative` let a variant whose allocation
is 0 be chosen by that same hash.

Both comparisons moved by one: `>=` in `assign_variant`, `<` in `_select_variant`. The hash and the
existing tests are untouched.

## Verification Strategy

```bash
cd services/experimentation && uv run --no-project --python 3.13 \
  --with-requirements requirements.txt --with-requirements requirements-dev.txt \
  python -m pytest -q tests
```

- Red first: `tests/unit/test_traffic_boundaries.py` added, code untouched →
  `2 failed, 68 passed`. The failures are `test_zero_traffic_rejects_a_user_who_hashes_to_zero`
  and `test_a_zero_allocation_variant_is_never_chosen`; the third new test already passed.
- After the change: `70 passed`.
- No existing test failed, so the stop rule did not fire. #2988's flaky CI test
  (`test_zero_traffic_assigns_nobody_but_existing_users_keep_their_variant`) can no longer admit
  a user at a share of 0.
