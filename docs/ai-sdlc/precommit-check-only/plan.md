# Plan: commit-stage hooks alert, they do not rewrite files (#2354)

Two problems seen in the #2354 session. (1) `ruff`, `ruff-format` and `shfmt` rewrote staged files: the
commit failed, pre-commit stashed and restored the tree, and changes had to be re-staged; two commits failed
that way. (2) The config sets no `default_stages`, so hooks without `stages` ran on every git hook type:
36 hook lines on each checkout and the whole suite on push.

Changes: `default_stages: [pre-commit]`; `ruff` loses `--fix`; `ruff-format` runs `--check --diff`; `shfmt`
runs `-d`; `scripts/fix.sh` applies the fixers on demand to the files changed against `origin/main`.
Hooks that already name their stages (`commit-msg`, `unit-tests`, `shift-left-*`) are unchanged.

Not changed here: `trailing-whitespace`, `end-of-file-fixer`, `insert-license`, `terraform_fmt` and
`terraform_docs` still edit files, and moving heavy hooks to pre-push needs a workflow change, because CI
runs hooks by id at the pre-commit stage.

## Verification Strategy

- `tests/unit/test_precommit_check_only.py`: five checks, red before the change and green after.
- `pre-commit validate-config` passes; `pre-commit run shift-left-parity --all-files` passes.
- Hooks run per stage, before and after: post-checkout 36 -> 1, post-merge 1, pre-push 8.
- `pre-commit run ruff` and `ruff-format` by id (as CI does) still resolve and pass.
