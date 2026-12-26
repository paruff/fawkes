# Plan: the status page shows every nightly suite per environment, with 7 nights of history (#3417)

Part of goal #3415. Step 1 of #3417: answer the two design questions for the owner to confirm. This plan changes
no behaviour.

## Where things stand (main, 2026-12-21)

| Suite | Workflow | Schedule (UTC) | Cluster today | Result today |
|---|---|---|---|---|
| Golden path verification | `golden-path-verification.yml` | daily 03:00 | `GOLDEN_PATH_KUBECONFIG` | per-plane JSON reports, published |
| AKS smoke | `aks-smoke-tests.yml` | daily 04:30 | `GOLDEN_PATH_KUBECONFIG` | pytest, log only |
| LAN release gate | `release-gate-lan.yml` | daily 05:00 | k3s-lan | `make test-live-lan`, log only |
| LAN smoke report | `lan-smoke-report.yml` | daily 05:30 | k3s-lan | JUnit counted by `scripts/test-live-lan-report.sh`, log only |
| Golden path acceptance | `golden-path-acceptance-tests.yml` | Mondays 06:00 | `GOLDEN_PATH_KUBECONFIG` | per-plane JSON artifact, not published |
| Member journeys | #3416 (not built) | nightly | k3s-lan and fawkes-dev-aks | not built |

- `scripts/generate-platform-status.sh` reads only `reports/golden-path-<plane>-*validation-*.json`.
- The publish job in `golden-path-verification.yml` force-pushes an orphan commit to `platform-status`, so each
  night replaces the last and no history is kept.
- Three suites take their cluster from `GOLDEN_PATH_KUBECONFIG`, which names no environment. A report has to say
  which environment it ran against, or the page can't put it in the right row.

## Question 1: how the suites hand their reports to the publisher

**Proposal: each suite uploads one report artifact; one publish workflow, started by `workflow_run` when any
suite finishes, downloads it and regenerates the page.**

- One writer to `platform-status`. The suites finish within 30 minutes of each other (04:30, 05:00, 05:30), so
  suites that each push to the branch would race and need retries.
- The suites keep read-only permissions; only the publisher needs `contents: write`.
- One generator, extended (the issue's constraint). The publish job in `golden-path-verification.yml` moves into
  the new publisher, so the page has one source.

Not chosen: each suite appending its own report to the branch. It gives every suite write access and push races,
and saves only the `workflow_run` hop.

### The report shape

One file per suite, environment and run: `suite-<suite>-<environment>-<UTC timestamp>.json`.

```json
{
  "suite": "lan-smoke-report",
  "environment": "k3s-lan",
  "run_url": "https://github.com/paruff/fawkes/actions/runs/123",
  "started_at": "2026-12-21T05:30:04Z",
  "finished_at": "2026-12-21T05:41:52Z",
  "conclusion": "failure",
  "summary": {"total": 120, "passed": 111, "failed": 3, "skipped": 6}
}
```

- `environment` is one of `k3s-lan`, `dev`, `staging`, set by the workflow, never guessed from the kubeconfig.
- pytest suites write it from their JUnit file with one small helper (`scripts/write-suite-report.py`), reusing
  what `scripts/test-live-lan-report.sh` already counts. Golden path verification sums its plane reports into one
  suite report and keeps the per-plane detail below the table.
- A run that tested nothing (pytest exit 2 to 5, or no JUnit file) writes `conclusion: "error"` with zero counts,
  so it shows red, not green.

## Question 2: where the 7-night history lives

**Proposal: a `history/` folder on the `platform-status` branch, with ordinary commits instead of an orphan
force-push.**

- The publisher adds each suite report to `history/<YYYY-MM-DD>/` and deletes folders older than 14 nights, so the
  branch stays small and the page always has 7 full nights to draw from.
- The generator reads `history/` and needs no token, network or Actions API at generation time, so a local run
  gives the same page as CI.
- The history is plain files anyone can read or fix with git.

Not chosen: reading history back from the Actions API. It needs a token in the generator, artifacts expire, and
a night with no run is hard to tell apart from a run whose artifact is gone.

## What the page shows

One row per suite and environment: suite, environment, passed, failed and skipped counts, the run link, and 7
marks for the last 7 nights (🟢 passed, 🔴 failed or error, ⚪ no data). A suite with no report for a night
shows ⚪ for that night. A suite with no report at all shows "no data" with the date of its last report, never
green. The weekly acceptance suite gets one mark per week, labelled with its date.

## For the owner to confirm

1. Question 1: per-suite artifact plus one `workflow_run` publisher (proposed), or each suite pushes its own report.
2. Question 2: `history/` on the `platform-status` branch with 14 nights kept (proposed), or the Actions API.
3. Which environment `GOLDEN_PATH_KUBECONFIG` points at today, and what "staging" is (a namespace on
   fawkes-dev-aks, or its own kubeconfig). Until a suite runs against staging, staging rows show "no data".

## Steps (each PR under 5 files)

1. This plan.
2. A failing unit test for the generator: one `suite-*.json` report per suite gives one row per suite and
   environment, and a missing suite shows "no data". Then the generator change. No workflow change.
3. `scripts/write-suite-report.py` (JUnit to the report shape) with its unit test.
4. One PR per suite to write and upload its report (workflow changes, owner approval).
5. The publisher workflow and `history/` (workflow change, owner approval), retiring the publish job in
   `golden-path-verification.yml`.
6. The 7-night marks in the generator, test first.

Member journeys (#3416) write the same report shape from the start.

Decided (owner, 2026-12-21): question 1 and question 2 as proposed. fawkes-dev-aks is staging; until a suite
prints its kube context, the environment each suite reports is set in its workflow.

Built: step 2, a Nightly suites table in `scripts/generate-platform-status.sh` with one row per suite and
environment and a "no data" row for a known suite with no report (`tests/unit/test_platform_status_suites.py`).

## Verification Strategy

- Unit tests run the generator against fixture reports in a temporary directory: every suite and environment
  gets its row, a missing night shows ⚪, a suite with no reports shows "no data" and never 🟢, and history older
  than 7 nights is ignored.
- The helper's unit test feeds it JUnit files with passes, failures, errors and skips, and an empty run.
- After the publisher lands: a `workflow_dispatch` run of one suite updates its row within one publish run, and
  a deliberately broken run turns its mark red (the check in #3415's Verify).
- The issue's own checks: the page in Backstage lists all six suites with an environment each, a skipped night
  shows "no data", and 7 marks show after a week of runs.

## Progress

- Step 3: `scripts/write-suite-report.py` writes the report from a JUnit file (`tests/unit/test_write_suite_report.py`).
- Step 4, golden path verification: `scripts/write-suite-report.py --plane-reports` sums the plane reports; the publish job writes and uploads the suite report as staging, and each leg names its kube context (`tests/unit/test_golden_path_verification_status_report.py`).
- Step 4, LAN release gate: `release-gate-lan.yml` passes `--junitxml` through `PYTEST_ADDOPTS`, keeps the exit code, writes and uploads the report, and names its kube context (`tests/unit/test_release_gate_status_report.py`).
- Step 4, LAN smoke report: `scripts/test-live-lan-report.sh` writes its report when `SUITE_REPORT_DIR` is set, and `lan-smoke-report.yml` uploads it and names its kube context (`tests/unit/test_lan_smoke_report_status.py`).
- Step 4, AKS smoke: `aks-smoke-tests.yml` keeps its JUnit file and exit code, writes the report as staging and uploads it, and names its kube context (`tests/unit/test_aks_smoke_status_report.py`).
- k3s-lan is the dev environment (owner, 21 Dec): the LAN release gate and LAN smoke report write `--environment dev`, so the page's rows read dev and staging. The kube context stays named k3s-lan.
- Step 6, 7-night marks: the Nightly suites table gains a Last 7 nights column, oldest first, from the newest run of each night (🟢, 🔴, ⚪ for no run, nights older than 7 ignored); the weekly acceptance suite gets one mark with its date. `STATUS_TODAY` fixes the day for tests (`tests/unit/test_platform_status_suites.py`).
- Step 4, golden path acceptance: `golden-path-acceptance-tests.yml` names its kube context and writes and uploads the suite report as staging from the plane reports, before the failing step; with no cluster it records an error (`tests/unit/test_golden_path_acceptance_status_report.py`).
- Step 5, history helper: `scripts/update-status-history.py` files each report under `history/<night>/` by the night its name gives, removes nights older than 14, and stages every kept report for the generator (`tests/unit/test_update_status_history.py`). The publisher workflow that calls it, and retiring the verification publish job, follow in their own PR.
- Red nights open issues (#3419): `.github/workflows/nightly-issues.yml` runs `scripts/nightly-issues.py` after each publish and after the member journeys. A suite's newest scheduled or manual run on main opens one `nightly-red` issue when red, comments on each further red run and closes it when green; no data changes nothing (`tests/unit/test_nightly_issues.py`). `issues: write` is its only permission. Run on GitHub since 25 Dec 2026, with that permission alone. It finds its issues by author, not by label: the label search left out #3731, so one red run opened #3735 too.
