# Plan: the skill-lint allowlist ratchet only sees what a commit touches (#2900)

`.agents/skills/_lint/hook.sh` exits 1 for every allowlisted name in its file args. pre-commit
passes the changed files on a commit but every `SKILL.md` for `--all-files`, so a full run tripped
on the 105 skills still on the allowlist and every goal's final `pre-commit run --all-files` failed.

The hook now reads `git diff --cached --name-only` and applies the ratchet only to a file in that
set. `check_router.py` and `check.py` still run on every invocation, unchanged. Nothing else moved:
the allowlist, the schema check and `.github/workflows/skill-lint.yml` (which already compares with
the base commit) are untouched.

The trade-off: `pre-commit run skill-lint <file>` with nothing staged no longer reports that file's
allowlist entry. Commits are what the ratchet exists for, and `--all-files` is a check that the
lint itself passes, not a ratchet trigger.

## Verification Strategy

```bash
pre-commit run skill-lint --all-files
bats tests/bats/unit/test_skill_lint_hook.bats
```

- Red first: hook untouched, new bats file → `ok 1` (a staged allowlisted skill fails) and
  `not ok 2 --all-files (nothing staged) passes and still runs both checks`. The full hook run
  printed eight `... is on the skill-lint allowlist` errors and failed.
- After the change: `1..2` both `ok`, and `pre-commit run skill-lint --all-files` → `Passed`.
- The bats file uses a temporary repository and stubs `python3` to log its arguments, so it proves
  both halves: the staged case still fails, and `check_router.py` and `check.py` still run.

## Progress

- 26 Dec 2026, #3176: `check.py` has `from __future__ import annotations`, so the lint loads on Python 3.9
  (checked with Python 3.9.25: main fails with the `dict | None` TypeError, this change gives `FAIL (new): 0`).
  `scripts/hooks-doctor.sh --skill-lint` says whether `check.py` and `check_router.py` load on the `python3` on
  PATH, and `make doctor` (`scripts/shift-left.sh doctor`) runs it first and exits 1 when it can't. A repo with no
  skill lint gets `ok`. Tests: `tests/unit/test_skill_lint_check.py` (parses the lint as 3.9) and
  `tests/bats/unit/test_hooks_doctor.bats`, both red on main.
