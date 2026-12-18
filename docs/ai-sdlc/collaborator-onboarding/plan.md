# Plan: ready the repo for a second human contributor

Fawkes is getting its first human collaborator. The owner decided, on 2026-12-18:

- **Blocked status removed** from Project #7. A Blocked card stayed Blocked after its blocker
  closed (#3057 sat Blocked behind closed #2953). Native blocked-by links clear themselves, and
  `is:blocked` finds them. Blocked issues stay in _Backlog_.
- **Needs human kept**, with Gate saying what it waits on and the assignee saying who.
- **Main needs 1 approving review** (ruleset `main-protection`), and admins can bypass it at merge
  time. Already applied; stale approvals were already dismissed on push.
- **Claiming:** collaborators are added to Project #7, assign themselves, and move the card to
  _In Progress_.

This PR changes:

- `scripts/board-sync.sh blocked <issue-url> <blocker-url>` makes a native blocked-by link and
  moves the card to _Backlog_. It replaces the free-text reason and the Blocked status. With
  `set -e`, a failed link stops the script before the move, which keeps the guarantee from #2990.
- The _Working Together_ section of `docs/contributing.md` covers Ready, claiming, blocked issues,
  waiting on a person, and Done. It replaces the generic "Submitting Changes" list.

The board rules table in uFawkes.dev (`docs/ai-sdlc/suite-release/plan.md`) and
`scripts/setup-suite-board.sh` there get a separate PR in that repo.

## Verification Strategy

```bash
bats tests/bats/unit/test_board_sync.bats
shellcheck --norc -S warning scripts/board-sync.sh
pre-commit run --files docs/contributing.md scripts/board-sync.sh tests/bats/unit/test_board_sync.bats
```

- Red first: all 3 new tests failed against the old script. It never called
  `dependencies/blocked_by`, and it exited 0 when no blocker URL was given or the link failed.
- After the change: `1..3`, all `ok`. shellcheck is clean, and every pre-commit hook passes.
- The bats file stubs `gh`, so the tests made no live calls. The live API call was checked by hand
  on #3057 (`POST .../issues/3057/dependencies/blocked_by` with #2953's id).
