# Plan: fail the coverage script when service tests fail (#2930)

`scripts/coverage-services.sh` ran pytest with `|| true` and then read only the `TOTAL` line.
pytest-cov prints that line for a failing run too, so a service whose tests fail but whose coverage
clears `FAIL_UNDER` left the script at exit 0 — the Python Service Coverage job went green over
broken tests.

The fix keeps pytest's exit status in `pytest_rc`. When it is non-zero the row is printed as
`| <service> | <stmts> | TESTS FAILED (coverage <pct>%) |` and the script's exit code becomes 1.
Every service still gets a row (nothing exits early); a passing service's row and the `FAIL_UNDER`
behaviour are unchanged. `scripts/test-coverage-services.sh` pins the passing-above-floor,
passing-below-floor and failing-above-floor cases offline with a fake `uv`, and
`scripts/run-unit-tests.sh` runs it with the other offline suites.

A failing service also prints its captured pytest output to stderr, inside a `::group::<service> pytest
output` block, so the CI log names the failing test. Before this the output was captured and dropped,
leaving a red job with no test named. The table on stdout is unchanged and a passing service prints nothing extra.

## Verification Strategy

```bash
scripts/test-coverage-services.sh   # 3 x PASS, exit 0
scripts/run-unit-tests.sh           # 6 suites pass, test-coverage-services among them
pre-commit run shellcheck --files scripts/coverage-services.sh scripts/test-coverage-services.sh
pre-commit run shfmt --files scripts/coverage-services.sh scripts/test-coverage-services.sh
```

- Red first: on `main` the third case printed `FAIL  failing tests above the floor (exit 0, wanted 1)`;
  after the fix the same run prints three `PASS` lines.
- Output shown: `scripts/test-coverage-services.sh` gained two cases (now 5 x PASS). Red first, the
  failing-run case printed `FAIL  failing run hides pytest output`; a passing run must stay quiet.
- Failing run shows its reason, not just an exit code:
  `| demo | 10 | TESTS FAILED (coverage 90%) |` with `FAIL_UNDER=60`.
- Real services: a full `scripts/coverage-services.sh` run (~13 min) reports every service; any
  service it now marks `TESTS FAILED` has a failing test that this script used to hide, and is
  listed in the PR rather than fixed here.
