# Plan: pre-push PR size gate

**Traces to:** fawkes#2729

## Changes

1. Add `scripts/check-pr-size.sh`: added plus deleted lines against the merge-base
   with `origin/main`, lockfiles excluded, renames followed, limit 400.
2. Add a `pr-size` pre-push hook that runs it. No override flag exists; the human
   override stays the `large-pr-approved` label (then `SKIP=pr-size`).
3. Add `scripts/test-check-pr-size.sh` to the offline unit suites.
4. The artifact-chain hook already shipped (#2758). The bootstrap-drift hook waits
   on #2694 (`scripts/detect-drift.sh` does not exist yet). `ci-pr-size.yml` is
   unchanged: editing workflows needs maintainer approval.

## Verification Strategy

| Criterion                              | Evidence                                              | How                                  |
| -------------------------------------- | ----------------------------------------------------- | ------------------------------------ |
| Over 400 lines fails with split advice | Scenario exits 1 with "Split this"                    | `scripts/test-check-pr-size.sh`      |
| Lockfile, rename, docs-only edge cases | Counts 10, 0 and 30 lines respectively                | `scripts/test-check-pr-size.sh`      |
| Hook runs only at pre-push, offline    | `stages: [pre-push]`; script makes no network calls   | `.pre-commit-config.yaml`, review    |
| Artifact chain intact                  | This PR carries this plan with this section           | The `Artifact Chain` check           |
