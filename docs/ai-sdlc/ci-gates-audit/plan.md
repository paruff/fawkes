# Plan: deterministic quality and verification gates (workflow audit, 2026-12-24)

Audit of all 45 files in `.github/workflows/` at `414f1c3`, for review. Nothing here is implemented.
Every change below edits `.github/workflows/` or the ruleset, so each needs the owner's approval first
(`AGENTS.md` §6). It builds on [`ci-optimization`](../ci-optimization/plan.md) and
[`merge-gate`](../merge-gate/plan.md) and does not repeat what they settled.

**Two gates, as used here.** The *quality gate* decides whether a pull request may merge. The
*verification gate* decides whether what is on `main` works on a cluster and may be released.
*Deterministic* means: the same commit gives the same verdict, every check that reports can fail, and a
green verdict names the commit it covers.

## Evidence

- **Files:** every workflow read; `scripts/merge-gate.py`, `scripts/coverage-services.sh`.
- **Ruleset `main-protection`** (read through the API, updated 2026-12-24). Required checks:
  `Pre-commit · Base`, `🔗 Artifact Chain`, `Service images`, `dependency-review / Dependency Review`,
  `Merge gate`. Branches need not be up to date; one approving review; squash only; no merge queue.
- **Run history:** about 11,000 runs created 2026-12-17 to 2026-12-24, from the REST API. The API returns
  at most 1,000 runs per query, so a busy half-day may be cut short: treat counts as approximate. Durations
  are run start to last update, which re-runs inflate, so only medians are quoted.
- About 323 pushes to `main` and 578 pull request head commits in those 8 days.

## What already works (keep)

- `Merge gate` is required and fails on any red check, an API error, a timeout or an empty list.
- Every action is pinned by SHA; every job has `timeout-minutes` and the DORA start and finish lines.
- Cluster workflows fail, not pass, when their kubeconfig secret is missing.
- Terraform apply uses the plan of the merged commit, an approval environment and one-at-a-time concurrency.
- Fork pull requests cannot reach the self-hosted runner.

## Findings

### A. Quality gate

| # | Finding | Evidence |
|---|---|---|
| A1 | Checks that report but cannot fail | Trivy in `security-and-terraform.yml` has no exit code on findings; the uFawkesPipe scan runs with `fail-on-critical: false`; `terraform fmt -check ... \|\| echo` in `terraform-checks.yml`; cost tests `\|\| echo` and a summary that prints "✅ Validation tests: Passed" whatever happened in `terraform-tests.yml`; `service-python-tests.yml` passes a service with no `tests/`; `Security Scanning Status` only checks that three files exist; `phase-completion-verification-check` always exits 0 (729 runs, by design) |
| A2 | Inputs that change between runs of one commit | `terraform init -upgrade` in validate (two workflows) and in apply, while the plan it applies was made without `-upgrade`; `pip install pytest pytest-cov` unpinned in `service-python-tests.yml` and the golden path; `uv run --with pytest-cov` unpinned in `coverage-services.sh`; `pip install --upgrade pip` in four workflows; about ten tool downloads by `curl` or `wget`, one with a checksum |
| A3 | A path that is never found | Both service test jobs look for `../../../requirements-dev.txt` from `services/<name>/`, which is outside the repository (the root is `../..`). The `-f` test hides it, so the pinned dev tools are never installed there |
| A4 | Only one of four pre-commit layers runs in the pinned CI image | `Pre-commit · Base` uses `ufawkes-ci@sha256:…`; Language, Tool and Platform install their tools on `ubuntu-latest` each run |
| A5 | Docs build is not checked on a docs-only pull request | `mkdocs-validate` is in the Platform layer, which runs only when `platform/`, `charts/`, `infra/kubernetes/` or `tests/prometheus/` change. `deploy.yml` builds after merge |
| A6 | Pull requests are tested against a stale base | `strict_required_status_checks_policy` is false and there is no merge queue, at about 40 merges a day. `code-quality` failed on `main` 9 times in the period. `Main CI Gate` reads only `code-quality.yml` |
| A7 | Accessibility fails for a reason that is not accessibility | 12 of 38 pull request runs failed in `Install dependencies` (`npm ERESOLVE`, eslint 10 against `@typescript-eslint` 6) |

### B. The net on `main`

| # | Finding | Evidence |
|---|---|---|
| B1 | About half of `main` commits never finish their checks | `code-quality` and `idp-e2e-tests` use `cancel-in-progress: true` on every ref: 114 of 273 and 163 of 323 push runs were cancelled. `service-images.yml` already cancels only on pull requests |
| B2 | `main` shows red for a reason unrelated to the commit | `release-please` evaluates the release gate on every push and fails when it is not green: 104 of 323 runs. A real failure on `main` is harder to see |

### C. Verification gate

| # | Finding | Evidence |
|---|---|---|
| C1 | The release gate checks age, not the commit | `release-please.yml` accepts the latest completed `golden-path-verification` run on `main` if it is green and under 36 hours old. Commits merged after that run are released unverified. I found no check in `tests/smoke/test_argocd.py` or `validate-golden-path-gitops.sh` that the cluster is synced to the commit under test; confirm before relying on this |
| C2 | The cluster suites are red more often than green, and red reaches nobody | Failed runs: `golden-path-verification` 9 of 21, `aks-smoke-tests` 24 of 39 that ran (Degraded applications, an unsynced ExternalSecret), `release-gate-lan` 7 of 10, `detect-bootstrap-drift` 7 of 14, `verify-release-cluster` 8 of 9. Only `terraform-apply.yml` opens an issue on failure. These look like true findings about the clusters, not workflow defects |
| C3 | Verification follows the clock, not the change | Smoke tests run after a Terraform apply and nightly. A `platform/` change reaches the cluster through Argo CD and nothing verifies it until the next night |
| C4 | Jobs on the shared runner leave and share credentials | Four workflows write the kubeconfig to `$HOME/.kube/config`; two use `$RUNNER_TEMP` and `KUBECONFIG`. On a runner that persists, the file outlives the job and the last writer decides what an unconfigured job reaches. `detect-bootstrap-drift.yml` puts a webhook URL read from the cluster into a step output without masking it |
| C5 | Suites that no longer gate anything | `golden-path-acceptance-tests.yml` runs four of the nightly planes weekly (item 10 of the earlier plan, still open); `release-gate-lan.yml` stopped gating on 2026-12-12; the "full E2E" step in `idp-e2e-tests.yml` writes an empty JUnit file |
| C6 | Publishing to the cluster rarely completes | Golden path pushes failed 17 of 22 times (`smart-alerting` 13 of 16): auto-merge was off, a push was refused for `workflows` permission, one image build failed. The first two look fixed (#3701, `allow_auto_merge` is now true). Bump PR #3704 is open with `Pre-commit · Platform` red. Each bump is its own PR, needs a human approval and its merge is one more full run on `main` |

### D. Efficiency

Minutes are free on a public repository, so the cost is feedback time, queueing and noise. I could not
measure queue time or the concurrent job limit from here.

| # | Finding | Evidence |
|---|---|---|
| D1 | Terraform is validated three times on a Terraform pull request | `terraform-checks` and `terraform-pr-plan` both run init, validate and TFLint over every module (median 3.9 min each); `Pre-commit · Tool` runs fmt and TFLint again. On `main`, `terraform-checks` ran on all 323 pushes (median 3.7 min) |
| D2 | Service tests run up to three times | `Python Service Coverage` runs every service on any Python change (40 min timeout); `service-python-tests` runs the changed ones; the golden path runs its three again. `coverage-services.sh` already takes service names |
| D3 | Twelve or more workflows start on every pull request push; seven are jobs of under 30 seconds on their own runner | `ci-pr-size`, `ci-commit-lint`, `artifact-chain`, `phase-completion`, `review-tier`, `dependency-review`, `main-ci-guard` (three jobs): 550 to 780 runs each |
| D4 | A new comment per push | `code-quality` (summary and BATS), `terraform-tests` (cost) post with `createComment`; the text carries no result |
| D5 | Secret and vulnerability scans repeat | gitleaks three times, Trivy twice (known; waits on uFawkesPipe#323). `security-and-terraform` ran 876 times |

Not a finding: `opencode.yml` had 342 skipped runs. `issue_comment` cannot be filtered by text, so it stays.

## Changes, ranked

One small PR each, test first. Order is by value to determinism, then by risk.

| # | Change | Fixes | Risk |
|--:|---|---|---|
| 1 | Cancel in-progress runs only on pull requests in `code-quality.yml` and `idp-e2e-tests.yml` | B1 | Low. More runs finish on `main` |
| 2 | Release gate result becomes a job output; `release-please` is skipped, with a notice, when it is not green. No release PR or tag is cut either way | B2 | Low. `test_release_please_gate.py` must still show all four refusals |
| 3 | Remove or make real each check in A1: delete the file-exists steps and the fixed "Passed" summary; fail a service that has `requirements.txt` and no tests (or list the exempt ones); make `terraform fmt` block | A1 | Medium. May turn existing debt red: run each on `main` first and list what fails |
| 4 | Pin what A2 and A3 name: drop `-upgrade`, pin `pytest` and `pytest-cov` from the requirements files, fix the path, add checksums to the tool downloads | A2, A3 | Low |
| 5 | Release gate accepts a run only if its head commit is the commit being released, or the commits since touch nothing deployed (decision 2) | C1 | Medium. Needs the rule decided first |
| 6 | Every cluster job writes its kubeconfig under `$RUNNER_TEMP`, sets `KUBECONFIG` and removes it; mask the webhook URL | C4 | Low |
| 7 | A red scheduled suite opens or updates one issue per suite, and closes it when green | C2 | Low. Uses the pattern in `terraform-apply.yml` |
| 8 | One Terraform validation per event: the plan workflow is the pull request check; `terraform-checks` runs on `main` only for Terraform paths, plus nightly | D1 | Low. Seed invalid HCL to show it is still caught |
| 9 | One service test run: `coverage-services.sh` for the changed services on pull requests and all on `main`; remove the test job from `service-python-tests.yml` | D2 | Medium. The floor stays at 60% |
| 10 | Run Language, Tool and Platform pre-commit layers in the CI image if it holds their tools; move `mkdocs-validate` to run on `docs/**` and `mkdocs.yml` | A4, A5 | Medium. I have not inspected the image's contents |
| 11 | One "PR hygiene" workflow for the sub-30-second jobs, keeping the job names the ruleset requires; replace per-push comments with job summaries | D3, D4 | Medium. A renamed required check blocks every PR |
| 12 | Retire `golden-path-acceptance-tests.yml` and the placeholder E2E step; decide `release-gate-lan` (decision 4) | C5 | Low |

Not planned here: fixing the clusters behind C2, the accessibility dependency conflict (A7, a
`design-system/` change) and the red bump PR in C6. Each needs its own issue.

## Decisions for the owner

1. **Stale base (A6).** A merge queue tests the merged result before it lands; requiring up-to-date
   branches does the same at a high cost with 40 merges a day; the third option is to accept the risk
   and rely on item 1. Each workflow would need a `merge_group` trigger for a queue. I have not checked
   that the plan the organization is on offers merge queues.
2. **What "verified" means for a release (C1).** Exact commit, or "no deployed path changed since".
3. **Change-driven verification (C3).** Run the smoke suite after a `platform/` merge once Argo CD
   reports the new revision. Needs a design: how the workflow learns the sync finished.
4. **`release-gate-lan`.** Keep as a signal, gate on it again, or stop it.
5. **Vulnerability findings.** Should Trivy block, and from which severity? Today nothing does on a pull request.
6. **Image bump PRs (C6).** One PR per service per merge, each needing approval, or one batched PR.

## Verification Strategy

| Change | Evidence |
|---|---|
| All | A unit test in `tests/unit/` that reads the workflow YAML and fails before the edit, as `test_release_please_gate.py` does; `actionlint` and `check-github-workflows` pass |
| 1 | Two pushes to `main` close together: both `code-quality` runs complete |
| 2 | With the gate red, a push to `main` shows `release-please` skipped and no release PR changes; with it green, the release PR updates |
| 3, 4, 8, 9 | A seeded fault on a throwaway PR (unformatted HCL, invalid HCL, a failing service test, a service without tests) turns the check and `Merge gate` red; link each run |
| 4 | Two runs of one commit a day apart install the same versions (compare the logs) |
| 5 | The gate script run against a stubbed `gh`: green for the released commit, refused for an older verified commit |
| 6 | After a cluster job, `$HOME/.kube/config` is absent on the runner |
| 7 | A forced red run opens one issue; a second red run adds to it; a green run closes it |
| 10, 11 | The required check names are unchanged (compare with the ruleset) and a docs-only PR with a broken link fails |
| After | Measure the same 8-day figures again two weeks after the last merge: cancelled runs on `main`, red runs on `main` by workflow, median time to `Merge gate` |
