# Plan: retire tfsec from local tooling (#2385)

PR 3389 stopped running tfsec (the hook, its CI install and the `make lint-tool` line); Trivy's misconfig scan in
`security-and-terraform.yml` is the Terraform security check. This follow-up removes what still installs or expects
tfsec locally and the docs that list it as a hook.

## Changes

- `Brewfile`: no longer installs tfsec.
- `scripts/tools.sh check`: no longer reports tfsec as missing, so a fresh machine set up from the Brewfile passes.
- `.agents/skills/pre-commit-local/SKILL.md`: the Tool layer row no longer lists `terraform_tfsec`.
- `docs/PRE-COMMIT.md`: tfsec removed from the hook list and the install steps.

The version inventory row waits for PR 3374, which edits the neighbouring rows.

## Verification Strategy

- `tests/unit/test_no_tfsec.py` (from PR 3389) passes.
- `git grep -n -i tfsec -- Brewfile scripts/tools.sh .agents docs/PRE-COMMIT.md` prints nothing.
- `bash -n scripts/tools.sh`, shellcheck and the skill lint pass through the pre-commit hooks.
