# Plan: one shfmt for CI and the hooks (#2753)

`code-quality.yml` installed shfmt v3.8.0 with `go install`, while `.pre-commit-config.yaml` pins
v3.14.1-1. A file could pass one and fail the other. The Shell Script Linting job now installs the
`pre-commit` version pinned in `requirements-dev.txt` and runs `pre-commit run shfmt --all-files`, so
the version and flags (`-i 2 -ci -bn -sr`, `scripts/buildplatform.sh` excluded) have one definition.
The Go setup, install and version steps go; job names, timestamps, `timeout-minutes` and action SHAs stay.

Scope: the shfmt steps only. The `ruff` steps named in #2753 are untouched, so this is part of the
issue, not all of it. A separate commit fixes six shellcheck SC2337 warnings in `detect-changes`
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
