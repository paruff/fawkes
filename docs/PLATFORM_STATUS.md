# Platform Status

> **Machine-generated. Do not hand-edit.** Produced by `scripts/generate-platform-status.sh`
> from the latest `scripts/validate-golden-path-*.sh` reports. Regenerated nightly and
> on-demand by `.github/workflows/golden-path-verification.yml`.
>
> Last run: 2026-12-23T12:13:26Z — [workflow run](https://github.com/uFawkes/fawkes/actions/runs/51329346644)

| Plane | Status | Passed / Total | Last Checked |
|---|---|---|---|
| devex (java-fawkes-path) | 🟡 partial | 3/5 | 2026-12-23T03:01:27Z |
| devex (nodejs-fawkes-path) | 🟡 partial | 3/5 | 2026-12-23T03:03:03Z |
| devex (python-fawkes-path) | 🟡 partial | 3/5 | 2026-12-23T03:02:13Z |
| dora | 🟢 all passed | 2/2 | 2026-12-23T03:02:42Z |
| gitops (java-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-23T03:01:30Z |
| gitops (nodejs-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-23T03:03:06Z |
| gitops (python-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-23T03:02:15Z |
| observability (java-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-23T03:01:41Z |
| observability (nodejs-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-23T03:03:17Z |
| observability (python-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-23T03:02:26Z |
| pipeline (java-fawkes-path) | 🟢 all passed | 9/9 | 2026-12-23T03:01:44Z |
| pipeline (nodejs-fawkes-path) | 🟢 all passed | 9/9 | 2026-12-23T03:03:20Z |
| pipeline (python-fawkes-path) | 🟢 all passed | 9/9 | 2026-12-23T03:02:30Z |
| progressive-delivery | 🟢 all passed | 7/7 | 2026-12-23T03:02:42Z |
| resources (java-fawkes-path) | 🟢 all passed | 5/5 | 2026-12-23T03:01:46Z |
| resources (nodejs-fawkes-path) | 🟢 all passed | 5/5 | 2026-12-23T03:03:22Z |
| resources (python-fawkes-path) | 🟢 all passed | 7/7 | 2026-12-23T03:02:33Z |
| security (java-fawkes-path) | 🟢 all passed | 4/4 | 2026-12-23T03:01:52Z |
| security (nodejs-fawkes-path) | 🟢 all passed | 4/4 | 2026-12-23T03:03:29Z |
| security (python-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-23T03:02:41Z |

## Nightly suites

One row per suite and environment, from each suite's newest `reports/suite-<suite>-<environment>-*.json`
(#3417). A suite with no report shows no data, never green. The last column marks the last 7 nights,
oldest first (🟢 passed, 🔴 failed or tested nothing, ⚪ no run); the weekly acceptance suite gets one mark.

| Suite | Environment | Result | Passed | Failed | Skipped | Run | Finished | Last 7 nights |
|---|---|---|---|---|---|---|---|---|
| golden-path-verification | staging | 🟢 passed | 126 | 0 | 0 | [run](https://github.com/uFawkes/fawkes/actions/runs/51233576136) | 2026-12-23T03:03:47Z | ⚪⚪⚪⚪🟢🟢🟢 |
| aks-smoke | staging | 🟢 passed | 40 | 0 | 0 | [run](https://github.com/uFawkes/fawkes/actions/runs/51310400769) | 2026-12-23T10:33:21Z | ⚪⚪⚪⚪🔴🟢🟢 |
| release-gate-lan | dev | 🟢 passed | 43 | 0 | 6 | [run](https://github.com/uFawkes/fawkes/actions/runs/51253416634) | 2026-12-23T05:09:29Z | ⚪⚪⚪⚪⚪🟢🟢 |
| lan-smoke-report | dev | 🟢 passed | 111 | 0 | 20 | [run](https://github.com/uFawkes/fawkes/actions/runs/51329206703) | 2026-12-23T12:13:03Z | ⚪⚪⚪⚪⚪🔴🟢 |
| golden-path-acceptance | staging | 🟢 passed | 27 | 0 | 0 | [run](https://github.com/uFawkes/fawkes/actions/runs/51058301197) | 2026-12-22T12:36:20Z | 🟢 week of 2026-12-22 |
| member-journeys | — | ⚪ no data | | | | | never | |

## What this replaces

Prior to this, `docs/BACKLOG.md`'s per-phase status tables were hand-typed and
drifted from reality in both directions (see the Phase 2 audit this file's
generation was born from). This page is the single source of truth for
"is it actually working right now" - `BACKLOG.md` should link here, not
duplicate a status claim.
