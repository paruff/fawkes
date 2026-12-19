# Plan: blocked means a native "blocked by" link, and a guide for a second contributor (#3264)

Owner decisions (2026-12-18, #3264): Project #7 drops its Blocked status in favour of GitHub's
native blocked-by links; Needs human and Gate stay, routed by assignee; `main` needs one approving
review with admin bypass; collaborators join Project #7, self-assign and move cards to In Progress.

This PR covers the two criteria that live in this repo:

- `scripts/board-sync.sh blocked <issue> <blocker> [reason]` looks up the blocker's REST id, creates
  the link with `POST repos/{owner}/{repo}/issues/{n}/dependencies/blocked_by`, posts the reason as a
  comment if one is given, then moves the card to Backlog. The link comes first, so with `set -e` a
  failed link (or a failed comment) leaves the card where it was, keeping the #2990 rule that a card
  never moves without its explanation. Issues are a URL or `owner/repo#N`.
- `docs/contributing.md` gains "Working on the Board": Ready, claiming, blocked, waiting on a
  person, Done.

Not in this PR: the uFawkes.dev board rules and `setup-suite-board.sh` (separate PR there), and the
two owner steps in the Project #7 UI (delete the Blocked option, add the collaborator).

## Verification Strategy

```bash
bats tests/bats/unit/test_board_sync.bats
pre-commit run shellcheck --files scripts/board-sync.sh
pre-commit run shfmt --files scripts/board-sync.sh
! grep -n -- '--value "Blocked"' scripts/board-sync.sh
```

- Red first: against the old script, 8 of the 9 new tests failed (no link call, card moved to
  Blocked, usage accepted a missing blocker). "A failed comment stops the move" already passed.
- After the change all 9 pass. bats, shellcheck and shfmt are not installed in the authoring
  environment, so the runs above used a small local stand-in for bats; CI's Shell Script Tests and
  Shell Script Linting jobs are the real check.
- The bats file stubs `gh`, so no live issue was linked and no card moved. The dependencies
  endpoint was confirmed with a read (`GET .../issues/3264/dependencies/blocked_by` returned `[]`).
