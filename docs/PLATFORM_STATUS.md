# Platform Status

> **Machine-generated. Do not hand-edit.** Produced by `scripts/generate-platform-status.sh`
> from the latest `scripts/validate-golden-path-*.sh` reports. Regenerated nightly and
> on-demand by `.github/workflows/golden-path-verification.yml`.
>
> Last run: 2026-12-22T21:05:05Z — [workflow run](https://github.com/uFawkes/fawkes/actions/runs/51169531973)

| Plane | Status | Passed / Total | Last Checked |
|---|---|---|---|
| devex (java-fawkes-path) | 🟡 partial | 3/5 | 2026-12-22T21:03:54Z |
| devex (nodejs-fawkes-path) | 🟡 partial | 3/5 | 2026-12-22T21:02:43Z |
| devex (python-fawkes-path) | 🟡 partial | 3/5 | 2026-12-22T21:01:53Z |
| dora | 🔴 all failed | 0/2 | 2026-12-22T21:02:22Z |
| gitops (java-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-22T21:03:57Z |
| gitops (nodejs-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-22T21:02:46Z |
| gitops (python-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-22T21:01:56Z |
| observability (java-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-22T21:04:08Z |
| observability (nodejs-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-22T21:02:57Z |
| observability (python-fawkes-path) | 🟡 partial | 7/8 | 2026-12-22T21:02:07Z |
| pipeline (java-fawkes-path) | 🟢 all passed | 9/9 | 2026-12-22T21:04:11Z |
| pipeline (nodejs-fawkes-path) | 🟢 all passed | 9/9 | 2026-12-22T21:03:00Z |
| pipeline (python-fawkes-path) | 🟢 all passed | 9/9 | 2026-12-22T21:02:11Z |
| progressive-delivery | 🟢 all passed | 7/7 | 2026-12-22T21:02:23Z |
| resources (java-fawkes-path) | 🟢 all passed | 5/5 | 2026-12-22T21:04:13Z |
| resources (nodejs-fawkes-path) | 🟢 all passed | 5/5 | 2026-12-22T21:03:02Z |
| resources (python-fawkes-path) | 🟢 all passed | 7/7 | 2026-12-22T21:02:14Z |
| security (java-fawkes-path) | 🟢 all passed | 4/4 | 2026-12-22T21:04:19Z |
| security (nodejs-fawkes-path) | 🟢 all passed | 4/4 | 2026-12-22T21:03:08Z |
| security (python-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-22T21:02:22Z |

## Nightly suites

One row per suite and environment, from each suite's newest `reports/suite-<suite>-<environment>-*.json`
(#3417). A suite with no report shows no data, never green. The last column marks the last 7 nights,
oldest first (🟢 passed, 🔴 failed or tested nothing, ⚪ no run); the weekly acceptance suite gets one mark.

| Suite | Environment | Result | Passed | Failed | Skipped | Run | Finished | Last 7 nights |
|---|---|---|---|---|---|---|---|---|
| golden-path-verification | staging | 🔴 failed | 123 | 3 | 0 | [run](https://github.com/uFawkes/fawkes/actions/runs/51168845721) | 2026-12-22T21:04:37Z | ⚪⚪⚪⚪⚪🟢🔴 |
| aks-smoke | staging | 🟢 passed | 40 | 0 | 0 | [run](https://github.com/uFawkes/fawkes/actions/runs/51161960102) | 2026-12-22T20:29:08Z | ⚪⚪⚪⚪⚪🔴🟢 |
| release-gate-lan | dev | 🟢 passed | 43 | 0 | 6 | [run](https://github.com/uFawkes/fawkes/actions/runs/51108148613) | 2026-12-22T16:21:51Z | ⚪⚪⚪⚪⚪⚪🟢 |
| lan-smoke-report | dev | 🔴 failed | 105 | 9 | 17 | [run](https://github.com/paruff/fawkes/actions/runs/50982130530) | 2026-12-22T05:34:40Z | ⚪⚪⚪⚪⚪⚪🔴 |
| golden-path-acceptance | staging | 🟢 passed | 27 | 0 | 0 | [run](https://github.com/uFawkes/fawkes/actions/runs/51058301197) | 2026-12-22T12:36:20Z | 🟢 week of 2026-12-22 |
| member-journeys | — | ⚪ no data | | | | | never | |

## What this replaces

Prior to this, `docs/BACKLOG.md`'s per-phase status tables were hand-typed and
drifted from reality in both directions (see the Phase 2 audit this file's
generation was born from). This page is the single source of truth for
"is it actually working right now" - `BACKLOG.md` should link here, not
duplicate a status claim.
