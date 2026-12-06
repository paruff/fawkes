# Plan: CI PR size gate runs the shared script

**Traces to:** fawkes#2729 (workflow edit approved by the maintainer)

## Changes

1. `ci-pr-size.yml` checks out full history and runs `scripts/check-pr-size.sh`,
   the same script as the pre-push hook, instead of counting via the GitHub API.
2. The `large-pr-approved` label override is kept, read from the event payload.
3. `pr-size` stays local-only in `.shift-left.yml`, with the reason updated: CI runs the script directly.

## Verification Strategy

| Criterion                          | Evidence                                          | How                              |
| ---------------------------------- | ------------------------------------------------- | -------------------------------- |
| One size implementation            | `grep -rn "400" .github/workflows/ci-pr-size.yml` finds only the script call | review |
| Script behaves                     | Self-test runs in the job and passes              | The `PR Size Gate` check         |
| Override still works               | Job exits 0 on the label                          | Label this PR in a trial, human  |
| Artifact chain intact              | This PR carries this plan with this section       | The `Artifact Chain` check       |
