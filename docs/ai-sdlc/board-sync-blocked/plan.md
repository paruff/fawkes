# Plan: `board-sync.sh blocked` keeps the reason (#2990)

`board-sync.sh blocked` ran `gh issue edit --add-body`, a flag `gh` does not have. The card moved to
Blocked, the command then failed, and the reason was lost — an agent reporting a block left a card
with no explanation.

The reason is now a comment (`gh issue comment "$ISSUE_URL" --body "Blocked: $REASON"`) posted
*before* the status change, so a card can never be moved without one. With `set -e`, a failed
comment stops the script before the move. Nothing else in the script changed.

## Verification Strategy

```bash
! grep -n -- '--add-body' scripts/board-sync.sh
bats tests/bats/unit/test_board_sync.bats
pre-commit run shellcheck --files scripts/board-sync.sh
```

- Red first: the new bats file failed both tests — the first log line was `issue edit ... --add-body`
  rather than the comment, and a failing comment did not stop the move. `grep` found `--add-body`
  at line 47.
- After the change: `1..2` both `ok` — the comment is line 1 of the log with `Blocked: no cluster`,
  the move is line 2, and a failing comment leaves no `project item-edit` line. `grep` finds nothing
  and shellcheck (pre-commit's pinned `shellcheck-py` v0.11.0.1; no system binary here) passes.
- The bats file stubs `gh` and never calls the real one, so no live board moves were made.
