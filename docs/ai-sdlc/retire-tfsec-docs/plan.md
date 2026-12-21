# Plan: last tfsec mentions (#2385)

PR 3389 removed the tfsec hook; Trivy's misconfig scan (`security-and-terraform.yml`) is the Terraform security check.
PRs 3391 and 3394 cover the tooling and the developer docs. This one covers what is left outside history files.

## Changes

- `infra/terraform/modules/{aws,azure,gcp}/README.md`: the security scanner is Trivy (`trivy config .`), not tfsec.
- `docs/ai/foundation-7-platform-quality-guide.md`: the Terraform security line names Trivy.
- `docs/ai-sdlc/version-currency/inventory.md`: the tfsec row reads removed.

History stays as written: `CHANGELOG.md`, `data/issues/*.json`, `reports/`, older plans, and the bats test that says
tfsec is not needed to deploy.

## Verification Strategy

- After this PR and PRs 3391 and 3394, `git grep -i tfsec` outside those history files finds only
  `tests/unit/test_no_tfsec.py` and `scripts/validate-issue-109.sh` (already red on `main`, raised separately).
- The pre-commit hooks (markdownlint, terraform docs) pass on the changed files.
