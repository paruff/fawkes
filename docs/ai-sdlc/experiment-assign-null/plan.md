# Plan: outside the traffic share is not a 404 (#2722 item 2)

`assign_variant` in the manager returns `None` for three cases: unknown experiment, experiment not
running, and user outside the traffic share. The route turned all three into 404, so a caller could
not tell "no experiment" from "not in this one".

The owner decided (2026-12-10) that being outside the traffic share is a normal answer. The route
keeps the manager's `None`, then asks `manager.get_experiment`: when the experiment is missing or
not running it raises 404 as before, otherwise it returns 200 with `VariantAssignment(variant=None,
assigned_at=None)`. `VariantAssignment` makes both fields nullable, and the two READMEs say a null
variant means "not in the experiment".

`experiment_manager.py` and `test_assign_to_a_draft_is_404` are untouched, as the contract requires.

This branch is stacked on `fix/2722-experiment-allocation-422` (item 1) because both edit
`app/main.py`; rebase onto `main` once item 1 merges.

## Verification Strategy

```bash
cd services/experimentation && uv run --no-project --python 3.13 \
  --with-requirements requirements.txt --with-requirements requirements-dev.txt \
  python -m pytest -q tests
```

- Red first: `tests/unit/test_assign_outside_traffic.py` (supplied unchanged) fails on item 1's code
  with `AssertionError: {"detail":"Experiment not found"} assert 404 == 200`; the unknown-experiment
  case already passes and must keep passing.
- After the fix: `67 passed`, including `test_assign_to_a_draft_is_404`.
- Stop-rule check: `grep` for `VariantAssignment` and `variant` outside this service found no client
  that consumes the field; the only reader was the README's sample, which now declares
  `string | null`.
