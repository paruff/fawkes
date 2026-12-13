# Local hooks vs CI: parity audit (issue #2728)

Audit of why checks that CI failed on PRs #2688 and #2692–#2696 were not stopped locally.
Run 2026-12-06 against `main` at `1cf74db2`. Failure details come from the CI logs of each PR's latest run.

## Finding in one line

The hook config is not the main cause. A fresh clone plus `pre-commit install` rejects a bad shell
script, YAML file, missing end-of-file newline and Python file (all four tested; see
[Verification](#verification)). The failures reached CI because the hooks did not run on those commits
(not installed in the clone or worktree, or bypassed), and because four checks have no local hook, or run
a different tool version or scope.

## Table: red CI check → local hook

| PR | Red CI check | Local hook | Same as CI? | Verdict |
|---|---|---|---|---|
| #2693, #2694 | Shell Script Linting (`shfmt -d` on `scripts/detect-drift.sh`) | `shfmt` (pre-commit stage) | Same flags. Versions differ: hook `v3.14.1`, CI `v3.8.0` (`code-quality.yml`). Not the cause here: the file fails `shfmt -d` at any version (118 diff lines), so the hook did not run on it. | Hook exists; did not run. Version drift is gap G2 |
| #2688 | Shell Script Linting | `shfmt`, `shellcheck` | As above. CI's shellcheck job uses `severity: error`, the hook uses `warning` (stricter, so safe) | Hook exists; did not run |
| #2694, #2695 | Pre-commit · Base (`markdownlint`; earlier run: `end-of-file-fixer`) | `markdownlint`, `end-of-file-fixer` | Same hooks. CI runs `pre-commit run <id> --from-ref BASE`, so the same definition. `markdownlint --fix` rewrites files, so a local commit fails once and the fix must be re-staged | Hook exists; did not run, or fix was not re-staged |
| #2688 | Pre-commit · Terraform (`terraform_validate`, "files were modified by this hook") | `terraform_validate` | Same hook. `terraform init` rewrites lock files and `.terraform` content in CI | Needs terraform and provider downloads locally. See G4 |
| #2688 | Python Service Coverage (`scripts/coverage-services.sh`, `FAIL_UNDER=40`) | none | No hook. `unit-tests` runs `scripts/run-unit-tests.sh` only when `scripts/` changes | Gap G3 |
| #2693 | Artifact Chain (no `docs/ai-sdlc/<feature>/plan.md`) | none before this PR | `scripts/check-artifact-chain.sh` reproduces the failure locally (checked on #2693's head) | **Fixed here**: `artifact-chain` pre-push hook |
| #2688, #2692, #2696 (#2696 has since merged) | PR Size Gate (400 lines, `large-pr-approved` label) | none | Needs PR labels, which only GitHub has. Line count alone can be checked locally | Gap G1 |
| #2688 | Detect Bootstrap Drift | none | `kubectl diff` against the live cluster (the CI service account got `Forbidden` on `appprojects`); also a `jq` syntax error in the Slack payload step | Cannot run locally: needs cluster access. Workflow defect: G5 |
| Named in the issue; not red in the latest runs | YAML Linting, Python Lint & Test, Pre-commit · Language | `yamllint`, `ruff`, `ruff-format` | Same hooks (`pre-commit.yml` calls `pre-commit run <id>`). `code-quality.yml` runs `yamllint` and `ruff check .` over the whole repo, the hooks only over staged files | Hook exists; scope is narrower (staged vs whole repo) by design |

## Why the existing hooks did not stop these (checked)

| Suspect from the issue | Result |
|---|---|
| Hooks not installed in new clones/worktrees | **Likely cause.** `make pre-commit-setup` installs the hooks; nothing enforces that it ran. `shift-left-reinstall` repairs hooks only after a checkout or merge in a clone that already has the hook runner. Git worktrees share `.git/hooks` with the main clone, but a plain `git clone` made by an agent has none |
| `--no-verify` | Cannot be ruled out from history. The global Claude settings block `core.hooksPath` and the project forbids `--no-verify`, but a commit made in a clone without hooks leaves no trace either way |
| `SHIFT_LEFT_ALLOW_MISSING` skipping a tool | Not the cause: the failing tools (shfmt, markdownlint, end-of-file-fixer) are pre-commit-managed, not `require-tool` |
| Hook `files:` / `exclude:` narrower than CI | Not the cause for shell, YAML, EOF, Python. `shfmt` excludes `scripts/buildplatform.sh`, matching CI |
| `pre-commit` vs `pre-push` stage | Contributing: the checks that need a diff against `main` (artifact chain, size) had no hook at any stage |
| Version drift | Real for shfmt (G2); no other pinned tool differs |

## Gaps and follow-ups

| ID | Gap | Action |
|---|---|---|
| G0 | `artifact-chain` had no local hook | Fixed in this PR (`.pre-commit-config.yaml`, `.shift-left.yml`) |
| G1 (#2752) | No local check of the 400-line PR size gate | Follow-up issue (needs a script plus a decision on the label override) |
| G2 (#2753) | shfmt `v3.8.0` in CI vs `v3.14.1` in the hook; CI does not call the hook | Follow-up issue: edit `code-quality.yml` to run `pre-commit run shfmt --all-files` (workflow change, needs approval) |
| G3 (#2754) | Python Service Coverage has no local entry point | Follow-up issue: pre-push hook running `scripts/coverage-services.sh` for changed services |
| G4 (#2755) | `terraform_validate` rewrites files in CI and is not reproducible locally without provider downloads | Follow-up issue: ignore lock-file churn in the CI step, or run it in Docker locally |
| G5 (#2756) | Detect Bootstrap Drift runs on every PR, fails on RBAC and has a `jq` bug | Follow-up issue: needs a human decision on whether it belongs on PRs |
| G6 (#2757) | Nothing proves hooks are installed before a push | Follow-up issue: a `pre-push`-independent check, for example the CI "Pre-commit · Base" job failing early with "hooks were not run" using the stamp from `shift-left-stamp` |

## Verification

A fresh `git clone` of `main`, `pre-commit install` (what `make pre-commit-setup` runs after `pip install pre-commit`),
then one deliberately bad commit per class. All four were rejected:

| Class | File | Rejected by |
|---|---|---|
| Shell | `scripts/bad-shell.sh` (unquoted variable, wrong indent) | `shellcheck`, `shfmt` |
| YAML | `t/bad.yaml` (bad spacing, unclosed list) | `check-yaml`, `yamllint` |
| End of file | `t/eof.txt` (no final newline) | `end-of-file-fixer` |
| Python | `t/bad.py` (unused import, unformatted) | `ruff`, `ruff-format` |
