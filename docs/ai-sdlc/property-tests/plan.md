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

Follow-up fixes, both missed in the first PR because only ruff and the tests were run locally:

- CI runs `mypy tests/unit/`; the importlib loader in `test_score_generator.py` now narrows its Optional spec.
  `mypy --install-types --non-interactive --ignore-missing-imports tests/unit/` passes (68 files).
- `services/common/requirements-dev.txt` lacked `hypothesis`, so that service's tests failed to collect and
  the per-service coverage job reported NO RESULT for it. Pinned to the root version; `common` now runs 16
  tests at 86% coverage (was 77% before the pagination tests).
