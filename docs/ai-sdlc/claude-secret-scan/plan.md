# Plan: the Claude Code secret gate works from any directory and scans add-and-commit (#2509)

The `PreToolUse` Bash hook in `.claude/settings.json` had two faults. It ran
`scripts/hooks/pre-commit-secret-scan.sh` by a relative path, so from a subdirectory the script was
not found and every commit was denied. It also scanned only staged files before the command ran, so
`git add x && git commit` was scanned with nothing staged and passed. And it matched any command
containing `git` then `commit`, such as `git ... pre-commit`.

The owner approved changing `.claude/settings.json` for this (Slack, 2026-12-19, option A).

- `.claude/settings.json` calls the new `scripts/hooks/claude-secret-scan.sh` through
  `${CLAUDE_PROJECT_DIR:-.}`. If that script can't run, the hook still prints a deny.
- `claude-secret-scan.sh` acts only on a real `git commit`. It denies when the scan finds a secret or
  can't run. When the command also stages (`git add`, `commit -a` or `--all`), it scans with
  `--with-worktree`.
- `pre-commit-secret-scan.sh --with-worktree` adds modified and untracked files to the staged list.
  Without the flag it behaves as before.

Not changed: gitleaks in `pre-commit` and in CI.

## Verification Strategy

`tests/unit/test_claude_secret_scan.py` runs the exact command from `.claude/settings.json` against
a scratch git repo with a generated GitHub-token-shaped string. On `main`'s hook, 3 of its 5 cases
failed: add-and-commit with a secret was allowed, `commit -am` with a secret was allowed, and a clean
commit from a subdirectory was denied. With this change all 5 pass, including "a missing script
denies" and "`pre-commit run` is not scanned".
