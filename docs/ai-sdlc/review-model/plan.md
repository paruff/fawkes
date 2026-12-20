# Plan: enforce the layered review model

**Traces to:** #3183 (milestone: Continuous improvement) | **Roadmap:**
[`../release-roadmap/plan.md`](../release-roadmap/plan.md) | **Status:** Owner approved the
issue on 2026-12-16, including its `.github/` changes (`AGENTS.md` §6).

Repo facts were checked against `main` at `6510ec37` on 2026-12-16.

## What the repo has today

| # | Finding | Effect |
| --- | --- | --- |
| F1 | `.github/CODEOWNERS` is `* @paruff`. `main` has no classic branch protection (API: 404) | Every path has the same owner, so High-tier paths get no extra rule |
| F2 | The "agent reviewer" is the `/sdlc:review` command (forked onto `verifier`) and Copilot code review, which reads `.github/instructions/code-review.instructions.md`. `review.md` has no round state | The cap in `REVIEW.md` ("Rounds") is prose; nothing counts rounds |
| F3 | No review eval cases exist. A revert or post-merge bug has no path into a test of the reviewer | Prompt or model changes aren't scored |
| F4 | `code-review.instructions.md` still checks function length, docstrings, naming and "no TODO", which `REVIEW.md` tells reviewers to skip. Its `[SUGGESTION]` level is unbounded | The two files disagree |
| F5 | `PULL_REQUEST_TEMPLATE.md` has no Testing, Risk or How to revert section | The owner can't read a PR's risk or its undo from the description |

## Approach

Enforce with scripts a test can run, and keep the agent prompts thin: the prompt calls the
script and obeys its output.

- **Tiers (F1).** `scripts/review-tier.py` maps changed paths to `low`, `medium` or `high`
  using the table in `REVIEW.md`, and is the one place that table lives in code.
  `CODEOWNERS` gets an explicit line per High-tier path. A workflow runs the script on each
  PR, applies one `risk:<tier>` label, and for `high` posts a check, `owner-review`, that
  passes only once the owner has approved the PR head. Whether that check is *required* is a
  repository setting the owner makes; the plan states it and does not change it.
- **Round cap (F2).** The reviewer ends each review with a marker comment,
  `<!-- fawkes-review round=N head=SHA -->`. `scripts/review-rounds.py <PR>` reads the PR's
  comments and prints the round to run, and the commit to review from (round 1: the merge
  base; later rounds: the previous round's `head`). At round 4 it exits 2 with the "ask the
  author to reconsider the approach" message. `review.md` runs it first.
- **Review evals (F3).** `tests/review-evals/<case>.yml` holds the diff paths and content, and
  the findings a reviewer must raise. `scripts/review-eval.py` scores a reviewer's findings
  (JSON) against the cases: recall on the must-flag list, and false positives on a clean-diff
  case. `REVIEW.md` says a revert or post-merge bug adds a case, and a prompt or model change
  reports the score. Scoring is deterministic and tested; running a live model on the cases
  is the reviewer's job, not CI's, so no model cost lands in CI.
- **Instructions and template (F4, F5).** Delete the style checks and the `[SUGGESTION]`
  level; cap Minors at three. Add Testing, Risk and How to revert to the template.

## Batches

Each batch is one PR under 400 lines against `main`. Each edits its own row below.

| Batch | Delivers | Test first |
| --- | --- | --- |
| 1 (merged) | This plan | none: documents only |
| 2 (merged) | `scripts/review-tier.py` with 31 unit tests; one `CODEOWNERS` line per High-tier path, generated from the script's list. Evidence: this PR's own diff (`CODEOWNERS`, `scripts/`, `tests/`, `docs/`) reports `high`; a docs-only diff reports `low` | All 31 tests errored on collection before the script existed; once it did, 30 passed and the CODEOWNERS test failed until the lines were added |
| 3 (merged) | `.github/workflows/review-tier.yml`: `risk:<tier>` label, and the `owner-review` check. Owner-authored PRs pass with a notice, because GitHub doesn't let an author approve their own PR. Needs Batch 2 (`scripts/review-tier.py`) merged first. Evidence: `actionlint` exits 0; 8 workflow tests. Not verified: a live run on a real PR, which only happens once it's on `main` | All 8 workflow tests failed before the file existed |
| 4 (merged) | `scripts/review-rounds.py` with 8 unit tests on fixture comment lists; `review.md` runs it first and ends with the marker. Evidence: the tests cover round 1 to 4 and the exit code 2 with the message | All 9 tests errored on collection before the script existed; the `review.md` test failed until the command named the script and marker |
| 5 (merged) | `scripts/review-eval.py`, tests, three seed cases from reverts and post-merge fixes found in git history, the `REVIEW.md` section | Scorer tests fail against an empty stub |
| 6 (merged) | Instructions trimmed; template gains Testing, Risk, How to revert | A test that the instructions contain no style-level check and the template has the three headings fails first |

## Verification Strategy

- `uv run --python 3.14 --no-project --with pytest --with pyyaml python -m pytest -q` on each
  batch's new test file passes, and each was run red first.
- `scripts/review-tier.py` on this repo's own history: a docs-only PR reports `low`, a
  `.github/workflows/` PR reports `high`. Output is pasted in the Batch 2 PR.
- `actionlint` exits 0 on the new workflow (Batch 3).
- `scripts/review-rounds.py` against a real PR with seeded marker comments prints round 2 and
  the right base commit; the fourth round exits 2 (Batch 4).
- `scripts/review-eval.py` scores a hand-written findings file: a perfect set scores 1.0, an
  empty set scores 0.0 (Batch 5).
- The owner decides whether `owner-review` becomes a required check. Until then criterion 1
  is enforced by `CODEOWNERS` and the label, not by a merge block.
