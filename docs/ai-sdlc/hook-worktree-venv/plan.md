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
