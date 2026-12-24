# Plan: a red check stops a merge

**Traces to:** fawkes#3667 (workflow edits approved by the owner on 2026-12-23)

Only four checks are required, and most of the others filter by path, so they cannot be required one
by one. PR #3631 merged with its secret scan red and turned `main` red.

## Changes

1. `merge-gate.yml` runs on every pull request. `scripts/merge-gate.py` waits for every other
   workflow run and code scanning result on the head commit, and fails if one did not pass.
2. `Quality Summary` in `code-quality.yml` fails when one of its jobs fails, and includes Python
   Service Coverage.

## Decisions

- **Wait for the other runs instead of merging workflows into one.** The secret scan, the service
  tests and the Terraform checks live in separate workflows. The cost is one mostly idle runner per
  PR push.
- **`owner-review` is not counted.** It is red until a person approves, and the ruleset already
  requires a review.
- **`Main CI Gate` is counted.** While `main` is red, a PR that fixes `main` needs the
  pull request bypass that repository admins have.
- **An API error, a timeout or an empty list of checks never passes.**

## Verification Strategy

| Criterion | Evidence |
| --- | --- |
| Any failed check turns the gate red, and nothing else does | `tests/unit/test_merge_gate.py` |
| Correct on real history | The script run against the head commits of #3631 (red) and #3661 (docs only, green) |
| A failing unit test turns the job red | Throwaway PR, linked on #3667 |
| A docs-only PR gets a green result | Throwaway PR, linked on #3667 |

## Waiting on the owner

Merge, then add `Merge gate` to the required checks of the `main-protection` ruleset.

The merge gate reports on docs-only pull requests too.
