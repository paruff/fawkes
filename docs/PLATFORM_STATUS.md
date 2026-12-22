# Platform Status

> **Machine-generated. Do not hand-edit.** Produced by `scripts/generate-platform-status.sh`
> from the latest `scripts/validate-golden-path-*.sh` reports. Regenerated nightly and
> on-demand by `.github/workflows/golden-path-verification.yml`.
>
> Last run: 2026-12-22T12:37:28Z — [workflow run](https://github.com/uFawkes/fawkes/actions/runs/51059147605)

| Plane | Status | Passed / Total | Last Checked |
|---|---|---|---|
| devex (java-fawkes-path) | 🟡 partial | 3/5 | 2026-12-22T12:32:45Z |
| devex (nodejs-fawkes-path) | 🟡 partial | 3/5 | 2026-12-22T12:35:22Z |
| devex (python-fawkes-path) | 🟡 partial | 3/5 | 2026-12-22T12:34:07Z |
| dora | 🟢 all passed | 2/2 | 2026-12-22T12:34:35Z |
| gitops (java-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-22T12:32:47Z |
| gitops (nodejs-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-22T12:35:25Z |
| gitops (python-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-22T12:34:10Z |
| observability (java-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-22T12:32:58Z |
| observability (nodejs-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-22T12:35:36Z |
| observability (python-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-22T12:34:20Z |
| pipeline (java-fawkes-path) | 🟢 all passed | 9/9 | 2026-12-22T12:33:01Z |
| pipeline (nodejs-fawkes-path) | 🟢 all passed | 9/9 | 2026-12-22T12:35:39Z |
| pipeline (python-fawkes-path) | 🟢 all passed | 9/9 | 2026-12-22T12:34:24Z |
| progressive-delivery | 🟢 all passed | 7/7 | 2026-12-22T12:34:36Z |
| resources (java-fawkes-path) | 🟢 all passed | 5/5 | 2026-12-22T12:33:03Z |
| resources (nodejs-fawkes-path) | 🟢 all passed | 5/5 | 2026-12-22T12:35:40Z |
| resources (python-fawkes-path) | 🟢 all passed | 7/7 | 2026-12-22T12:34:27Z |
| security (java-fawkes-path) | 🟢 all passed | 4/4 | 2026-12-22T12:33:10Z |
| security (nodejs-fawkes-path) | 🟢 all passed | 4/4 | 2026-12-22T12:35:47Z |
| security (python-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-22T12:34:35Z |

## Nightly suites

One row per suite and environment, from each suite's newest `reports/suite-<suite>-<environment>-*.json`
(#3417). A suite with no report shows no data, never green. The last column marks the last 7 nights,
oldest first (🟢 passed, 🔴 failed or tested nothing, ⚪ no run); the weekly acceptance suite gets one mark.

| Suite | Environment | Result | Passed | Failed | Skipped | Run | Finished | Last 7 nights |
|---|---|---|---|---|---|---|---|---|
| golden-path-verification | staging | 🟢 passed | 126 | 0 | 0 | [run](https://github.com/uFawkes/fawkes/actions/runs/51058286335) | 2026-12-22T12:36:40Z | ⚪⚪⚪⚪⚪🟢🟢 |
| aks-smoke | staging | 🔴 failed | 39 | 1 | 0 | [run](https://github.com/uFawkes/fawkes/actions/runs/51058293219) | 2026-12-22T12:33:47Z | ⚪⚪⚪⚪⚪🔴🔴 |
| release-gate-lan | dev | 🔴 failed | 42 | 1 | 6 | [run](https://github.com/uFawkes/fawkes/actions/runs/51054131976) | 2026-12-22T12:11:47Z | ⚪⚪⚪⚪⚪⚪🔴 |
| lan-smoke-report | dev | 🔴 failed | 105 | 9 | 17 | [run](https://github.com/paruff/fawkes/actions/runs/50982130530) | 2026-12-22T05:34:40Z | ⚪⚪⚪⚪⚪⚪🔴 |
| golden-path-acceptance | staging | 🟢 passed | 27 | 0 | 0 | [run](https://github.com/uFawkes/fawkes/actions/runs/51058301197) | 2026-12-22T12:36:20Z | 🟢 week of 2026-12-22 |
| member-journeys | — | ⚪ no data | | | | | never | |

## What this replaces

Prior to this, `docs/BACKLOG.md`'s per-phase status tables were hand-typed and
drifted from reality in both directions (see the Phase 2 audit this file's
generation was born from). This page is the single source of truth for
"is it actually working right now" - `BACKLOG.md` should link here, not
duplicate a status claim.
