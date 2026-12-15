# Plan: the pre-commit tool job passes a token to `tflint --init`

Found while getting #3141 (Argo CD bump, #3054) through CI. `Pre-commit · Tool` failed twice (attempts 1 and 2,
different runner IPs) with `tflint --init failed ... GET .../tflint-ruleset-aws/releases/tags/v0.29.0: 403 API rate
limit exceeded`. It passed on #3140, so it is intermittent.

Root cause: the `terraform_tflint` hook runs `tflint --init`, which fetches the AWS plugin's release from GitHub's API.
The "Run tool hooks" step set no token, so the call was unauthenticated and shared the runner IP's 60-per-hour limit.
`terraform-checks.yml` already passes `GITHUB_TOKEN: ${{ github.token }}` to the same command and does not fail this way.

Change: add `env: GITHUB_TOKEN: ${{ github.token }}` to that one step in `.github/workflows/pre-commit.yml`. The token is the
workflow's own, with the existing read-only permissions; no new secret. The owner asked on 2026-12-15 for the failing
workflow on #3141 to be resolved, which is why this workflow is edited.

Also fixed, because editing the file made `actionlint` report them and the hook must not be bypassed: four
`git diff ... | grep -q` pipelines in the change-detection and Go steps (SC2337). Under `pipefail`, `grep -q` exits on its
first match, `git diff` can then get SIGPIPE (exit 141), and the pipeline can report "no match" when files did change,
silently skipping a lint layer. They now send grep's output to `/dev/null` instead of using `-q`.

## Verification Strategy

- `tests/unit/test_precommit_workflow_tflint_token.py` written red first (`GITHUB_TOKEN` was None), now green.
- This PR's own `Pre-commit · Tool` run exercises `tflint --init`. A pass on it, and on a rerun of #3141, is the real proof;
  an intermittent failure can pass by luck once, so look at whether the 403 no longer appears across several runs.
- `test_no_pipeline_ends_in_grep_q` fails on `main`'s version of the file (4 lines) and passes now; a second test shows the guard
  matches the old pattern.
