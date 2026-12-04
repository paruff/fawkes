# Plan: acceptance assessment, test fixes and remediation report

**Traces to:** fawkes#2627 | fawkes#2126 (CI-gated `terraform apply`)

## Changes

1. Add the acceptance coverage matrix and remediation report
   (`ACCEPTANCE-ASSESSMENT.md`, REPORT) with the gaps each test found.
2. Fix the AT-E0-001 and AT-E0-002 validation failures and add the
   AT-BETA-04-01 SSO validation script with its Makefile target.
3. Add the CI-gated Terraform workflow. A pull request runs fmt, validate,
   tflint and, where the state backend is configured, `terraform plan`;
   the apply runs only on `main` behind the `terraform-apply` environment.
4. Keep the BDD suite in `tests/bdd`, the DORA dashboards and per-service
   `requirements-dev.txt` as on `main`; the PR does not remove them.

## Verification Strategy

| Criterion                                  | Evidence                                                  | How                                                        |
| ------------------------------------------ | --------------------------------------------------------- | ---------------------------------------------------------- |
| Dev requirements resolve with pytest 9     | `pip install -r requirements-dev.txt` exits 0             | The `Python Lint & Test` and `e2e-tests` checks            |
| Shared library pins stay in step           | `services/common` tests pass, including `test_pins`       | The `Test (common)` check                                  |
| The SSO script is formatted                | `shfmt -i 2 -ci -bn -sr -d` prints no diff                | The `Shell Script Linting` check                           |
| The reconcile CronJob passes the scanner   | No HIGH finding in `reconcile-bootstrap-job.yaml`         | The `Trivy` check                                          |
| Terraform plan does not fail on a backend  | Plan is skipped, with a notice, until state vars are set  | The `Terraform Plan` check                                 |
| No tests or dashboards are deleted         | `git diff --diff-filter=D origin/main...HEAD` lists none under `tests/` | The `PR Size Gate` and the diff itself            |
| The artifact chain is intact               | This PR carries this plan with this section               | The `Artifact Chain` check                                 |
