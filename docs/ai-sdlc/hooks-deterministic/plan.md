# Plan: deterministic hooks (hermetic, pinned, fail-closed, fast)

**Traces to:** fawkes#2730

## Changes

1. Add `scripts/hooks-doctor.sh` and `make hooks-doctor`: hook files installed, every
   `rev:` a tag or SHA, every `additional_dependencies` entry `==`-pinned, and the
   stage and CI check of each hook.
2. Move the `unit-tests` hook to pre-push (16s on commit); CI runs it with
   `--hook-stage pre-push` so it is not skipped.
3. Document the tfsec `--soft-fail`; `ci-commit-lint.yml` fails on a hook-bypass trailer.
4. `.hook-tools` pins the PATH tools hooks run; `hooks-doctor` fails on version drift. The two
   hooks that use the network (kubeval, argocd-validate) run at pre-push, not on commit (vendoring: #2762).
5. Add `scripts/hook-escape-rate.sh` and the first value in `docs/METRICS.md`.

6. Follow-up: `terraform_validate`, `mkdocs-validate`, `promtool-test-rules` (each over 5s) move to
   pre-push with callers updated; `hooks-doctor` derives each hook's CI workflow from `.github/workflows`.

## Verification Strategy

| Criterion                                   | Evidence                                                    | How                                         |
| ------------------------------------------- | ----------------------------------------------------------- | ------------------------------------------- |
| hooks-doctor fails without hooks or pins    | `scripts/test-hooks-doctor.sh` passes 4 scenarios           | `unit-tests` hook and the Pre-commit check  |
| unit-tests still runs in CI                 | `pre-commit.yml` runs it with `--hook-stage pre-push`       | The `Pre-commit` check                      |
| Bypass trailers fail                        | `Skip-Hooks:` regex in `ci-commit-lint.yml`                 | The `Commit Lint` check                     |
| Escape rate recorded                        | `docs/METRICS.md` carries 3.3 % (1/30)                      | `scripts/hook-escape-rate.sh 30`            |
| PATH tool versions match pins                | `test-hooks-doctor.sh` drift scenario fails, match passes   | `unit-tests` hook                           |
| The artifact chain is intact                | This PR carries this plan with this section                 | The `Artifact Chain` check                  |
