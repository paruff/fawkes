# Plan: make the per-service coverage table complete

`make test-coverage-services` reported NO RESULT for 9 of 19 services. Root causes, from the actual errors:

1. Eight services: `uv` chose the newest local interpreter (3.15), which has no wheels for greenlet, pyo3 and
   others, so it tried to compile them from source and failed. The services target 3.13 (Dockerfiles and
   `setup-python-env`). The script now runs `uv run --python 3.13` (`COVERAGE_PYTHON` overrides it).
2. `experimentation`: `requirements.txt` was bumped to `httpx==0.27.2` by dependabot while
   `requirements-dev.txt` stayed on `0.26.0`, so installing both is unsatisfiable. Dev now matches runtime.

Not changed here: wiring the table into CI, and any coverage thresholds.

## Verification Strategy

- Before: the 9 services printed NO RESULT. After: each runs its tests and prints a total
  (devex-survey-automation 62%, discovery-metrics 64%, experimentation 49%, feedback-cli 83%, friction-bot 82%,
  friction-cli 73%, insights 88%, space-metrics 81%, vsm 69%).
- `experimentation` resolves and its 2 tests pass with both requirements files installed together.
- shfmt, shellcheck and pre-commit pass on the changed files.
