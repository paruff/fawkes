# Platform Status

> **Machine-generated. Do not hand-edit.** Produced by `scripts/generate-platform-status.sh`
> from the latest `scripts/validate-golden-path-*.sh` reports. Regenerated nightly and
> on-demand by `.github/workflows/golden-path-verification.yml`.
>
> Last run: 2026-12-26T09:13:42Z — [workflow run](https://github.com/uFawkes/fawkes/actions/runs/51926645047)

| Plane | Status | Passed / Total | Last Checked |
|---|---|---|---|
| devex (java-fawkes-path) | 🟡 partial | 3/5 | 2026-12-26T09:11:00Z |
| devex (nodejs-fawkes-path) | 🟡 partial | 3/5 | 2026-12-26T09:12:34Z |
| devex (python-fawkes-path) | 🟡 partial | 3/5 | 2026-12-26T09:11:45Z |
| dora | 🟢 all passed | 2/2 | 2026-12-26T09:12:13Z |
| gitops (java-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-26T09:11:02Z |
| gitops (nodejs-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-26T09:12:37Z |
| gitops (python-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-26T09:11:47Z |
| observability (java-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-26T09:11:13Z |
| observability (nodejs-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-26T09:12:48Z |
| observability (python-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-26T09:11:58Z |
| pipeline (java-fawkes-path) | 🟢 all passed | 9/9 | 2026-12-26T09:11:16Z |
| pipeline (nodejs-fawkes-path) | 🟢 all passed | 9/9 | 2026-12-26T09:12:51Z |
| pipeline (python-fawkes-path) | 🟢 all passed | 9/9 | 2026-12-26T09:12:01Z |
| progressive-delivery | 🟢 all passed | 7/7 | 2026-12-26T09:12:14Z |
| resources (java-fawkes-path) | 🟢 all passed | 5/5 | 2026-12-26T09:11:18Z |
| resources (nodejs-fawkes-path) | 🟢 all passed | 5/5 | 2026-12-26T09:12:53Z |
| resources (python-fawkes-path) | 🟢 all passed | 7/7 | 2026-12-26T09:12:05Z |
| security (java-fawkes-path) | 🟢 all passed | 4/4 | 2026-12-26T09:11:24Z |
| security (nodejs-fawkes-path) | 🟢 all passed | 4/4 | 2026-12-26T09:12:59Z |
| security (python-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-26T09:12:13Z |

## Nightly suites

One row per suite and environment, from each suite's newest `reports/suite-<suite>-<environment>-*.json`
(#3417). A suite with no report shows no data, never green. The last column marks the last 7 nights,
oldest first (🟢 passed, 🔴 failed or tested nothing, ⚪ no run); the weekly acceptance suite gets one mark.

| Suite | Environment | Result | Passed | Failed | Skipped | Run | Finished | Last 7 nights |
|---|---|---|---|---|---|---|---|---|
| golden-path-verification | staging | 🟢 passed | 126 | 0 | 0 | [run](https://github.com/uFawkes/fawkes/actions/runs/51926340271) | 2026-12-26T09:13:17Z | ⚪🟢🟢🟢🟢🟢🟢 |
| aks-smoke | staging | 🟢 passed | 33 | 0 | 7 | [run](https://github.com/uFawkes/fawkes/actions/runs/51856852186) | 2026-12-25T22:23:05Z | ⚪🔴🟢🟢🔴🟢⚪ |
| release-gate-lan | dev | 🔴 failed | 42 | 1 | 6 | [run](https://github.com/uFawkes/fawkes/actions/runs/51781408261) | 2026-12-25T11:58:41Z | ⚪⚪🟢🟢🟢🔴⚪ |
| lan-smoke-report | dev | 🔴 failed | 109 | 2 | 20 | [run](https://github.com/uFawkes/fawkes/actions/runs/51785199847) | 2026-12-25T12:29:55Z | ⚪⚪🔴🟢🟢🔴⚪ |
| golden-path-acceptance | staging | 🟢 passed | 27 | 0 | 0 | [run](https://github.com/uFawkes/fawkes/actions/runs/51058301197) | 2026-12-22T12:36:20Z | 🟢 week of 2026-12-22 |
| member-journeys | — | ⚪ no data | | | | | never | |

## What this replaces

Prior to this, `docs/BACKLOG.md`'s per-phase status tables were hand-typed and
drifted from reality in both directions (see the Phase 2 audit this file's
generation was born from). This page is the single source of truth for
"is it actually working right now" - `BACKLOG.md` should link here, not
duplicate a status claim.
