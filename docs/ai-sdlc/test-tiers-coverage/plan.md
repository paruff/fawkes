# Plan: explicit test tiers and a real coverage signal

BDD is being retired in phases (KL-19) and the test strategy needs named gates. This adds `test-infra`,
`test-live`, `test-coverage`, `test-coverage-services` and `test-full` to the Makefile, plus
`scripts/coverage-services.sh`, which prints one coverage row per `services/*`.

Why a new coverage target: the CI gate runs `pytest --cov=. tests/unit/` and measures 9 statements
(`tests/unit/terraform_utils.py`), so its 80% says nothing about the product. The per-service table is
report-only here; `FAIL_UNDER=<pct>` turns it into a gate for a later CI change.

Not changed here: workflows (CI wiring and a rising threshold are a follow-up), `test-all`, and the nine
services whose tests do not run in the script's uv environment.

## Verification Strategy

- `make -n test-infra test-live test-coverage test-coverage-services test-full` resolves every recipe;
  `make test-infra` was red (no rule) before the change.
- `make validate-plane-cluster` (the first step of `test-live`) passes against the dev cluster.
- `scripts/coverage-services.sh` ran end to end: 19 services, 10 with a number, 9 reported as NO RESULT.
- `pre-commit` (shfmt, shellcheck, ruff) passes on the changed files.
