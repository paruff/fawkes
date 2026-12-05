# Plan: property tests for pagination and the SCORE generator

Part of the test-strategy work after BDD retirement started (KL-19). `fawkes_common.pagination` had no tests,
and `charts/score-transformer/generator.py` was only covered by BDD scenarios. Hypothesis is already a dev
dependency, so both get property tests instead of example tests.

Helm unittest was assessed and skipped: `charts/score-transformer` is a Jinja2 generator, not a Helm chart, and
the repo has no other charts.

Not changed here: the generator and pagination code (the properties pass against the current behaviour).

## Verification Strategy

- `services/common/tests/test_pagination.py`: 4 tests pass; mutating `offset` to `page * page_size` makes
  `test_params_are_always_clamped` fail, so the properties can fail.
- `tests/unit/test_score_generator.py`: 3 tests pass under `tests/pytest.ini`.
- `ruff check` and pre-commit pass on the changed files.
