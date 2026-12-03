# Plan: the python skeleton passes its own lint (#2354)

PipelineRun scaffolded-fawkes-path-rf9z5 failed in `lint-and-test`: the pipeline's `ruff check .`
and `ruff format --check .` flagged `tests/bdd/steps/health_steps.py` (import order, line length).
A scaffolded service must pass the golden path untouched, so the skeleton is fixed at the source.

## Verification Strategy

- `tests/unit/test_python_skeleton_lint.py` runs `ruff check` and `ruff format --check` with `--isolated` on a copy of the skeleton: red before, green after.
- `pytest tests/unit` on the rendered skeleton passes (6 tests), so lint was the only failure in that task.
- Live: the next PipelineRun passes `lint-and-test`.
