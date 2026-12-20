# Plan: one shfmt and one ruff for CI and the hooks (#2753)

`code-quality.yml` installed shfmt v3.8.0 with `go install`, while `.pre-commit-config.yaml` pins
v3.14.1-1. A file could pass one and fail the other. The Shell Script Linting job now installs the
`pre-commit` version pinned in `requirements-dev.txt` and runs `pre-commit run shfmt --all-files`, so
the version and flags (`-i 2 -ci -bn -sr`, `scripts/buildplatform.sh` excluded) have one definition.
The Go setup, install and version steps go; job names, timestamps, `timeout-minutes` and action SHAs stay.

The first PR changed the shfmt steps only. A second PR (2026-12-20) does the same for ruff, as the
owner asked on #2753: the Python Lint & Test job's "Ruff check" and "Ruff format check" steps run
`pre-commit run ruff` and `ruff-format` with `--all-files`, so they use the hook's pinned v0.17.7 and its
excludes (template skeletons, the reference fixture), not the `ruff` from `requirements-dev.txt`. Step
names stay. A separate commit fixes six shellcheck SC2337 warnings in `detect-changes`
because the actionlint hook blocks any commit that touches the file.

## Verification Strategy

```bash
! grep -nE 'shfmt@' .github/workflows/code-quality.yml     # red on main (line 436), green here
pre-commit run shfmt --all-files                            # the hook accepts every file: no reformat
pre-commit run actionlint --files .github/workflows/code-quality.yml
```

- Red first: on `main` the `shfmt@v3.8.0` install line is present.
- The shfmt hook already passes on every file, so switching the version reformats nothing.
- This PR's own Shell Script Linting job runs the hook in CI.

Ruff (second PR):

```bash
! grep -nE 'shfmt@|run: ruff ' .github/workflows/code-quality.yml   # red on main (lines 154, 157)
pre-commit run ruff --all-files && pre-commit run ruff-format --all-files
python3 -m pytest tests/unit/test_code_quality_uses_pre_commit.py   # red 2 failed on main, green 3
```

- Stop rule checked: on `main`, both the old commands (`ruff check .`: all checks passed; `ruff format
  --check .`: 1454 files formatted) and both hooks pass, so the switch rejects nothing the old steps accepted.
