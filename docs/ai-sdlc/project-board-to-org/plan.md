# Plan: move the suite board (Project #7) from the paruff user to the uFawkes org

**Status:** Approved 2026-12-23 (D1 to D4 at their defaults); batches 1 to 3 done and cut over to the org board on
2026-12-23; two owner steps open (access check, old board read-only). No issue opened yet; the batches below each become one.
**Traces to:** the repository move ([`../ufawkes-repo-move/plan.md`](../ufawkes-repo-move/plan.md)) and the GitHub App
goal (#3380). Repo facts below were read on 2026-12-23: no board was changed.

## Why

Project #7, "uFawkes Suite Release", belongs to the user `paruff` (private, 516 items, 16 fields: Status, Release,
Priority and Gate are custom). The repositories now live in the `uFawkes` org, so:

- a GitHub App token or an org member who is not `paruff` cannot read or edit the board (user-owned projects are not
  reachable by an app installation), which blocks the one-App plan in #3380;
- `AGENTS.md` section 9, `scripts/board-sync.sh` and `scripts/weekly-audit.sh` all name `--owner paruff` and project 7.

GitHub has no transfer for Project v2. The only route is to copy the board into the org, fill it again and repoint.

## Decisions (owner chose the defaults, in bold, on 2026-12-23)

| # | Question | Default |
| --- | --- | --- |
| D1 | Does the whole suite board move, or only Fawkes items? | **The whole board:** its title says suite, and splitting it loses cross-repo views. |
| D2 | Keep the title and accept a new project number? | **Keep the title; the number changes.** |
| D3 | Who gets access? | **Org members write; admins stay with the owner. The GitHub App joins when #3380 lands.** |
| D4 | How long does the old board stay? | **Read-only for 4 weeks after cutover, then archived (not deleted).** |

## What changes

`gh project copy 7 --source-owner paruff --target-owner uFawkes` copies the fields (with their options) and the views.
It does **not** copy issues or pull requests, only draft issues. Whether the built-in workflows (auto-add, auto-close)
copy: batch 1 found that all six do. The items are re-added by a script, which sets Status, Release, Priority
and Gate from the old board. The old board is never edited, so every step before cutover can be thrown away.

## Batches (each its own PR, under 400 lines)

| Batch | Delivers | Touches | Issue |
| --- | --- | --- | --- |
| 1 | The copied project exists in the org, linked to the suite repos, access set per D3; a record of which workflows copied | GitHub settings, this plan's Progress | to open |
| 2 | `scripts/board-migrate.sh` with a dry run that prints what it would add and set, and an apply mode that makes one `gh` call per card and field, stops below a GraphQL quota floor (exit 75) and resumes on a re-run; Status is set last | `scripts/`, `tests/bats/unit/` | to open |
| 3 | All references name the org board: `AGENTS.md` section 9 (owner approval needed), `scripts/board-sync.sh`, `scripts/weekly-audit.sh`, `tests/bats/unit/test_board_sync.bats`, `docs/contributing.md`, `docs/BACKLOG.md`, and the plans that quote the URL | `scripts/`, `docs/`, `AGENTS.md` | to open |
| 4 | Cutover: freeze edits, run the migrate script once more, switch, set the old board read-only, record the date | GitHub settings, this plan's Progress | to open |

Batch 3 may exceed five files; the owner approves that when it opens. Other uFawkes repos that name Project 7 (for
example uFawkes.dev) are outside this repo and need their own change; batch 1 lists them.

## Verification Strategy

- **Structure (batch 1):** `gh project field-list <new> --owner uFawkes` shows the same 16 fields, and the single-select
  options for Status, Release, Priority and Gate match the old board's, in the same order.
- **Items (batch 2, dry run, then apply):** the new board's item count equals the old board's (516 at the time of
  writing, recounted at cutover), and the count per Status, per Release, per Priority and per Gate is identical.
  A sample of 20 cards, chosen across repos and statuses, matches field by field.
- **Failure first:** the bats test for the script feeds it an item with a missing field value and expects it to log the
  item and carry on, never to skip it silently.
- **Quota:** the apply run logs the GraphQL cost left after each batch and stops below a set floor, not when `gh` fails.
- **References (batch 3):** `grep -rn -- "--owner paruff\|projects/7" --exclude-dir=.git .` finds only the archived
  documents; the two commands in `AGENTS.md` section 9 return the next card from the new board.
- **Cutover (batch 4):** `scripts/board-sync.sh claim` and `pr-ready` on a real card change both fields on the new
  board, and the old board shows no change since the freeze.

## Rollback

Until batch 4, delete the new project; nothing else depends on it. After batch 4, make the old board writable again
and revert batch 3. The old board is kept for the period in D4 for this reason.

## Risks

- **The quota:** about 500 adds and up to 2,000 field updates; the script paces itself, so the run may take hours.
- **Hidden state:** insights charts and workflows may not copy; batch 1 records what did not.
- **Other repos' references** are found by search, so an unlisted one breaks quietly until someone notices.

## Progress

- 23 Dec 2026: plan written. Owner chose the defaults for D1 to D4.
- 23 Dec 2026, batch 1: `gh project copy 7` made the org project
  [uFawkes project 1](https://github.com/orgs/uFawkes/projects/1), "uFawkes Suite Release", private, 0 items. The field
  names and the Status, Release, Priority and Gate options match the old board; all four views and all six workflows
  copied, every workflow enabled. It is linked to `uFawkes/fawkes` (the old board linked no repo). The board had no
  draft issues, so none were lost. Not done: access per D3 (org members write) is whatever the org default gives, and
  is still to be checked in the project's settings by an org admin.
- Risk for batch 2: the copied workflow "Item added to project" sets Status on every add, and "Item closed" and
  "Pull request merged" move cards. The script must set Status last and re-read it, or the workflows must be switched
  off for the migration and back on at cutover. Decide this in batch 2's issue.
- 23 Dec 2026, batch 2: `scripts/board-migrate.sh` (`dry-run`, `apply`, `verify`) and `tests/bats/unit/test_board_migrate.bats`
  (10 tests, written first; they failed with the script missing). It differs from the plan in one way: no aliased
  batch mutations, because `gh project item-list` returns no issue node ids and a lookup per card would cost more than
  it saves. It stays under the quota with a floor and resumes. Status is set last, after a wait, because the GraphQL API
  cannot switch project workflows off. Dry run against the real boards (read-only, about 200 points): 516 cards to add,
  161 Release, 195 Priority, 79 Gate and 516 Status values to set, 0 cards without a URL. Nothing was applied.
- 23 Dec 2026, batch 2 apply: ran on the real boards (974 changes, 1 failed add: `uFawkes.dev#179`). The quota guard read
  the REST `rate_limit` endpoint, which lags the GraphQL budget (it said 1754 left when 70 were), so the floor never
  fired and `verify` then hit the hard limit. The guard now asks GraphQL (`rateLimit { remaining resetAt }`), and
  `dry-run` and `verify` check it too. `test_board_migrate.bats` has two new tests for this, failing first.
- 23 Dec 2026, batch 3 (scripts): `scripts/board-sync.sh` and `scripts/weekly-audit.sh` read `BOARD_OWNER`, `BOARD_NUMBER`
  and `BOARD_TITLE` (defaults `uFawkes`, `1`, "uFawkes Suite Release") instead of `paruff` and project 7.
  `test_board_sync.bats` expectations changed first and failed; a new test covers the override. `create-goal` passed
  `--project 7` to `gh issue create`, which takes a project title, so it now passes `BOARD_TITLE`. `waiting-on-me`'s
  query returns real cards from the org board. Not done in this PR: `AGENTS.md` (owner changes it), the docs (next PR),
  and `--repo paruff/fawkes` in both scripts (the repo name, not the board).
- 23 Dec 2026: `verify` printed the first line of its sorted summary (`gate=PR review 77`) as its success message. It now
  prints the card total. `test_board_migrate.bats` has a test for it that failed first.
- 23 Dec 2026, cutover: the references switched when the owner merged #3541 (scripts), #3544 (docs) and #3545
  (`AGENTS.md`) between 11:36 and 11:43 UTC, and #3548 (the `verify` message) at 11:58 UTC. Evidence: `board-migrate.sh
  verify` exited 0 with 516 cards and every Status, Release, Priority and Gate count equal on both boards, once after the
  apply and again after the merges. The old board was not edited at any point. At 12:03 UTC the org board held 519
  items (three added after the switch) and the old board 516. Open, both owner steps: (1) an org admin confirms that
  members have write access to the org board (D3; not visible to the agent); (2) the old board is made read-only for
  4 weeks (D4) and then archived. At 12:03 UTC it was still open (`closed: false`). Other uFawkes repositories that
  name Project 7 were not searched.
