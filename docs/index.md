# Platform Status

> **Machine-generated. Do not hand-edit.** Produced by `scripts/generate-platform-status.sh`
> from the latest `scripts/validate-golden-path-*.sh` reports. Regenerated nightly and
> on-demand by `.github/workflows/golden-path-verification.yml`.
>
> Last run: 2026-12-25T20:40:44Z — [workflow run](https://github.com/uFawkes/fawkes/actions/runs/51845003072)

| Plane | Status | Passed / Total | Last Checked |
|---|---|---|---|
| devex (java-fawkes-path) | 🟡 partial | 3/5 | 2026-12-25T09:39:36Z |
| devex (nodejs-fawkes-path) | 🟡 partial | 3/5 | 2026-12-25T09:38:00Z |
| devex (python-fawkes-path) | 🟡 partial | 3/5 | 2026-12-25T09:38:47Z |
| dora | 🟢 all passed | 2/2 | 2026-12-25T09:39:15Z |
| gitops (java-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-25T09:39:38Z |
| gitops (nodejs-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-25T09:38:02Z |
| gitops (python-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-25T09:38:49Z |
| observability (java-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-25T09:39:49Z |
| observability (nodejs-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-25T09:38:13Z |
| observability (python-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-25T09:39:00Z |
| pipeline (java-fawkes-path) | 🟢 all passed | 9/9 | 2026-12-25T09:39:52Z |
| pipeline (nodejs-fawkes-path) | 🟢 all passed | 9/9 | 2026-12-25T09:38:17Z |
| pipeline (python-fawkes-path) | 🟢 all passed | 9/9 | 2026-12-25T09:39:03Z |
| progressive-delivery | 🟢 all passed | 7/7 | 2026-12-25T09:39:16Z |
| resources (java-fawkes-path) | 🟢 all passed | 5/5 | 2026-12-25T09:39:54Z |
| resources (nodejs-fawkes-path) | 🟢 all passed | 5/5 | 2026-12-25T09:38:18Z |
| resources (python-fawkes-path) | 🟢 all passed | 7/7 | 2026-12-25T09:39:07Z |
| security (java-fawkes-path) | 🟢 all passed | 4/4 | 2026-12-25T09:40:00Z |
| security (nodejs-fawkes-path) | 🟢 all passed | 4/4 | 2026-12-25T09:38:26Z |
| security (python-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-25T09:39:15Z |

## Nightly suites

One row per suite and environment, from each suite's newest `reports/suite-<suite>-<environment>-*.json`
(#3417). A suite with no report shows no data, never green. The last column marks the last 7 nights,
oldest first (🟢 passed, 🔴 failed or tested nothing, ⚪ no run); the weekly acceptance suite gets one mark.

| Suite | Environment | Result | Passed | Failed | Skipped | Run | Finished | Last 7 nights |
|---|---|---|---|---|---|---|---|---|
| golden-path-verification | staging | 🟢 passed | 126 | 0 | 0 | [run](https://github.com/uFawkes/fawkes/actions/runs/51764236154) | 2026-12-25T09:40:17Z | ⚪⚪🟢🟢🟢🟢🟢 |
| aks-smoke | staging | 🟢 passed | 33 | 0 | 7 | [run](https://github.com/uFawkes/fawkes/actions/runs/51844862090) | 2026-12-25T20:39:50Z | ⚪⚪🔴🟢🟢🔴🟢 |
| release-gate-lan | dev | 🔴 failed | 42 | 1 | 6 | [run](https://github.com/uFawkes/fawkes/actions/runs/51781408261) | 2026-12-25T11:58:41Z | ⚪⚪⚪🟢🟢🟢🔴 |
| lan-smoke-report | dev | 🔴 failed | 109 | 2 | 20 | [run](https://github.com/uFawkes/fawkes/actions/runs/51785199847) | 2026-12-25T12:29:55Z | ⚪⚪⚪🔴🟢🟢🔴 |
| golden-path-acceptance | staging | 🟢 passed | 27 | 0 | 0 | [run](https://github.com/uFawkes/fawkes/actions/runs/51058301197) | 2026-12-22T12:36:20Z | 🟢 week of 2026-12-22 |
| member-journeys | — | ⚪ no data | | | | | never | |

## What this replaces

Prior to this, `docs/BACKLOG.md`'s per-phase status tables were hand-typed and
drifted from reality in both directions (see the Phase 2 audit this file's
generation was born from). This page is the single source of truth for
"is it actually working right now" - `BACKLOG.md` should link here, not
duplicate a status claim.
