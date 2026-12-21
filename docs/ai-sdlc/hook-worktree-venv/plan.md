# Plan: the pytest pre-push hook finds the main checkout's venv from a worktree (#2728)

`tests/hooks/run-unit-tests.sh` used `./.venv` or else `python3`. A linked git worktree has no `.venv`,
so on a machine where `python3` lacks pytest the hook stopped the push with "pytest missing". Agents
work in worktrees, so the fastest way past a blocked push was to bypass the hook (gap G6 of the
parity audit in `docs/reference/hook-ci-parity-audit.md`).

The hook now looks in three places, in order: `./.venv`, `<git common dir>/../.venv` (normal clone: next
to `.git`) and `<git common dir>/.venv` (bare repo: inside it). It never skips the check and never
passes when pytest is missing; it only finds the interpreter that has it.

Not changed on purpose: `require-tool` stays fail-closed (spec R4, AC-SHIFT-02). Tools like mkdocs and
Docker are still required, and `SHIFT_LEFT_ALLOW_MISSING=<tool>` remains the loud, explicit skip.

## Verification Strategy

```bash
scripts/test-hook-venv.sh        # 3 x PASS
scripts/run-unit-tests.sh        # 8 suites pass, test-hook-venv among them
# in a worktree with no .venv of its own:
tests/hooks/run-unit-tests.sh    # runs pytest from the main checkout's .venv
```

- Red first: on `main`, the clone-worktree and bare-worktree cases print `FAIL ... (got 'none')`.
- A worktree's own `.venv` still wins (case 2 passes before and after).
- Real run: the hook ran `pytest tests/unit` (804 passed) from a worktree with no `.venv`.

## Follow-up: `make hooks-env` for the rest of the hooks (2026-12-14)

The pytest hook now finds a venv, but other hooks run plain `python3` or `mkdocs`: `hooks-doctor.sh`,
the artifact-chain and CI-parity checks need PyYAML, and the pre-push docs build needs the pinned
`mkdocs` and `mkdocs-material`. In a fresh worktree they failed with `No module named 'yaml'` or
`... 'material'`, three times in one session.

`scripts/hooks-env.sh` (`make hooks-env`) builds one venv, `.venv-hooks` in the main checkout (found through
the git common dir, shared by every worktree), from the pinned files only: `requirements-dev.txt` plus the
two mkdocs lines of `requirements.txt`. `eval "$(scripts/hooks-env.sh --print-path)"` puts it on PATH. It
installs nothing a hook did not already need and skips no hook.

Verification: `pytest tests/unit/test_hooks_env.py` (6 tests, red first); a real `make hooks-env` run, then
`python -c "import yaml, pytest, material"` and `mkdocs --version` from the new PATH; and this change's own
commit and push ran their hooks with only that PATH.

## Follow-up: the pytest hook puts its venv first on PATH (2026-12-22)

The hook ran pytest with the project venv (3.14) but left `PATH` alone, so the tests' own `python3` children
(`scripts/test-live-lan-report.sh`) were macOS system Python 3.9. Two tests failed on
`from datetime import UTC`, blocking `git push` although CI was green. (An earlier version of this note also blamed
eight hooks-doctor failures on `No module named 'yaml'`; those came from a scratch `python3` without yaml that was put
first on PATH while working around this, not from the hook.)
The hook now prepends the chosen venv's `bin` to `PATH` before it runs pytest, so every child `python3` is
the venv's. It still never skips the check.

Verification: `scripts/test-hook-venv.sh` has a new case, "the venv's bin is first on PATH" (red on `main`:
`got 'no'`, green after). Real run: the push of this change, with no PATH tricks, ran the unit suite green.
