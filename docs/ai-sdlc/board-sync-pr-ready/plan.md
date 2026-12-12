# board-sync-pr-ready — plan (#2521 follow-up)

`scripts/board-sync.sh pr-ready` moved a card to `Needs human` and set
`Gate = PR review` in one `gh project item-edit` call with two `--field`
flags. `gh` applies only the last one, so the status silently stayed
`In Progress` while the gate changed — noticed while handing off #2393,

# 2394, #2644 and #2521

Fix: one `gh project item-edit` call per field, with a comment saying why,
so the script does not get "simplified" back.

## Verification Strategy

- `bash -n scripts/board-sync.sh` — syntax.
- Round trip on a real card: `claim` #2521 (status → In Progress), then the
  fixed `pr-ready`, then
  `gh project item-list 7 --query 'is:open'` shows
  `status=Needs human gate=PR review` — both fields, from one command.
  Before the fix the same run left `status=In Progress gate=PR review`.
- No other action uses two `--field` flags (`grep -n -- '--field' scripts/board-sync.sh`).
