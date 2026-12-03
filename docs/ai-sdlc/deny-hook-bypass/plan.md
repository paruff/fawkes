# Plan: the agent cannot bypass git hooks (#2354)

Three layers make a hook gate real: the agent-side guard stops the bypass, the git hook enforces locally,
and CI is the authority. The first was missing: the Bash PreToolUse hook only ran a secret scan on
`git commit`, so `--no-verify` went through.

`scripts/hooks/deny-hook-bypass.sh` denies `--no-verify`, `git commit -n`, `SKIP=` / `LEFTHOOK=` / `HUSKY=`
and `core.hooksPath`, and tells the agent to fix the failing hook. Quoted strings and heredoc bodies are
ignored, so a commit message can mention `--no-verify`. It is added to the existing Bash group in
`.claude/settings.json`. The OpenCode plugin has no equivalent yet.

## Verification Strategy

- `tests/unit/test_deny_hook_bypass.py`: 8 bypass forms are denied, 7 ordinary commands (including quoted and heredoc mentions) pass, and the script is wired into the Bash PreToolUse group. 16 cases, red before the script existed, green after.
- Live: after merge, a `git commit --no-verify` attempted by the agent is refused with the reason.
