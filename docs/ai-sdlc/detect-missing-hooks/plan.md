# Plan: flag commits made without the git hooks (#2757)

Hooks run only where `make pre-commit-setup` ran. A fresh clone or an agent that skips them leaves no
trace, so CI is the first signal (gap G6 in `docs/reference/hook-ci-parity-audit.md`; #2694 and #2695
reached CI with lint failures the hooks would have stopped).

Per the owner's decision of 2026-12-10, a commit-msg hook adds a trailer and CI only warns, at first.

- `scripts/hook-trailer.sh add <msgfile>` appends `Hooks-Run: pre-commit` once, via
  `git interpret-trailers`. The `conventional-commit-msg` hook calls it after a valid subject.
- `scripts/hook-trailer.sh check` reads the PR's commits (`gh api --paginate`) and prints a
  `::warning` for each non-exempt commit without the trailer. It always exits 0.
- `ci-commit-lint.yml` gains a checkout and one warn-only step, and explicit read-only permissions.
- Exempt: merge commits, bot authors (`type: Bot` or a `[bot]` login), the GitHub web editor
  (committer `web-flow`), and release-please's `chore(main): release` commits.

A person can type the trailer by hand, so this finds forgotten hooks, not deliberate ones. Failing the
job is a separate decision. The existing bypass-trailer check (`skip-hooks:` and friends) is unchanged.

## Verification Strategy

```bash
scripts/test-hook-trailer.sh     # 11 x PASS
scripts/run-unit-tests.sh        # 8 suites pass, test-hook-trailer among them
pre-commit run actionlint --files .github/workflows/ci-commit-lint.yml
gh api --paginate repos/paruff/fawkes/pulls/2694/commits | scripts/hook-trailer.sh check
```

- Red first: `scripts/test-hook-trailer.sh` failed with the script missing; the first implementation
  then flagged a commit that had the trailer, because jq's `^`/`$` do not match at inner line breaks.
  The test caught it and the regex now uses explicit newline anchors.
- Real data: the last command flags #2694's four non-merge commits and exempts its merge commit.
- This PR's own commits go through the hook, so CI should print no warning for them.
