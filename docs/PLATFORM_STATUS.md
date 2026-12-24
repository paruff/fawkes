# Platform Status

> **Machine-generated. Do not hand-edit.** Produced by `scripts/generate-platform-status.sh`
> from the latest `scripts/validate-golden-path-*.sh` reports. Regenerated nightly and
> on-demand by `.github/workflows/golden-path-verification.yml`.
>
> Last run: 2026-12-24T13:49:15Z — [workflow run](https://github.com/uFawkes/fawkes/actions/runs/51598170453)

| Plane | Status | Passed / Total | Last Checked |
|---|---|---|---|
| devex (java-fawkes-path) | 🟡 partial | 3/5 | 2026-12-24T09:35:13Z |
| devex (nodejs-fawkes-path) | 🟡 partial | 3/5 | 2026-12-24T09:34:27Z |
| devex (python-fawkes-path) | 🟡 partial | 3/5 | 2026-12-24T09:35:58Z |
| dora | 🟢 all passed | 2/2 | 2026-12-24T09:36:26Z |
| gitops (java-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-24T09:35:16Z |
| gitops (nodejs-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-24T09:34:30Z |
| gitops (python-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-24T09:36:00Z |
| observability (java-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-24T09:35:26Z |
| observability (nodejs-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-24T09:34:41Z |
| observability (python-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-24T09:36:11Z |
| pipeline (java-fawkes-path) | 🟢 all passed | 9/9 | 2026-12-24T09:35:29Z |
| pipeline (nodejs-fawkes-path) | 🟢 all passed | 9/9 | 2026-12-24T09:34:44Z |
| pipeline (python-fawkes-path) | 🟢 all passed | 9/9 | 2026-12-24T09:36:14Z |
| progressive-delivery | 🟢 all passed | 7/7 | 2026-12-24T09:36:27Z |
| resources (java-fawkes-path) | 🟢 all passed | 5/5 | 2026-12-24T09:35:32Z |
| resources (nodejs-fawkes-path) | 🟢 all passed | 5/5 | 2026-12-24T09:34:46Z |
| resources (python-fawkes-path) | 🟢 all passed | 7/7 | 2026-12-24T09:36:18Z |
| security (java-fawkes-path) | 🟢 all passed | 4/4 | 2026-12-24T09:35:37Z |
| security (nodejs-fawkes-path) | 🟢 all passed | 4/4 | 2026-12-24T09:34:53Z |
| security (python-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-24T09:36:26Z |

## Nightly suites

One row per suite and environment, from each suite's newest `reports/suite-<suite>-<environment>-*.json`
(#3417). A suite with no report shows no data, never green. The last column marks the last 7 nights,
oldest first (🟢 passed, 🔴 failed or tested nothing, ⚪ no run); the weekly acceptance suite gets one mark.

| Suite | Environment | Result | Passed | Failed | Skipped | Run | Finished | Last 7 nights |
|---|---|---|---|---|---|---|---|---|
| golden-path-verification | staging | 🟢 passed | 126 | 0 | 0 | [run](https://github.com/uFawkes/fawkes/actions/runs/51556669180) | 2026-12-24T09:36:45Z | ⚪⚪⚪🟢🟢🟢🟢 |
| aks-smoke | staging | 🔴 failed | 31 | 2 | 7 | [run](https://github.com/uFawkes/fawkes/actions/runs/51597993072) | 2026-12-24T13:48:26Z | ⚪⚪⚪🔴🟢🟢🔴 |
| release-gate-lan | dev | 🟢 passed | 43 | 0 | 6 | [run](https://github.com/uFawkes/fawkes/actions/runs/51582192756) | 2026-12-24T12:11:20Z | ⚪⚪⚪⚪🟢🟢🟢 |
| lan-smoke-report | dev | 🟢 passed | 111 | 0 | 20 | [run](https://github.com/uFawkes/fawkes/actions/runs/51587367276) | 2026-12-24T12:43:18Z | ⚪⚪⚪⚪🔴🟢🟢 |
| golden-path-acceptance | staging | 🟢 passed | 27 | 0 | 0 | [run](https://github.com/uFawkes/fawkes/actions/runs/51058301197) | 2026-12-22T12:36:20Z | 🟢 week of 2026-12-22 |
| member-journeys | — | ⚪ no data | | | | | never | |

## What this replaces

Prior to this, `docs/BACKLOG.md`'s per-phase status tables were hand-typed and
drifted from reality in both directions (see the Phase 2 audit this file's
generation was born from). This page is the single source of truth for
"is it actually working right now" - `BACKLOG.md` should link here, not
duplicate a status claim.
