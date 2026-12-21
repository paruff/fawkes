# Platform Status

> **Machine-generated. Do not hand-edit.** Produced by `scripts/generate-platform-status.sh`
> from the latest `scripts/validate-golden-path-*.sh` reports. Regenerated nightly and
> on-demand by `.github/workflows/golden-path-verification.yml`.
>
> Last run: 2026-12-21T22:39:47Z — [workflow run](https://github.com/paruff/fawkes/actions/runs/50916646871)

| Plane | Status | Passed / Total | Last Checked |
|---|---|---|---|
| devex (java-fawkes-path) | 🟡 partial | 3/5 | 2026-12-21T22:37:49Z |
| devex (nodejs-fawkes-path) | 🟡 partial | 3/5 | 2026-12-21T22:37:04Z |
| devex (python-fawkes-path) | 🟡 partial | 3/5 | 2026-12-21T22:38:35Z |
| dora | 🟢 all passed | 2/2 | 2026-12-21T22:39:04Z |
| gitops (java-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-21T22:37:52Z |
| gitops (nodejs-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-21T22:37:06Z |
| gitops (python-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-21T22:38:38Z |
| observability (java-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-21T22:38:03Z |
| observability (nodejs-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-21T22:37:17Z |
| observability (python-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-21T22:38:48Z |
| pipeline (java-fawkes-path) | 🟢 all passed | 9/9 | 2026-12-21T22:38:05Z |
| pipeline (nodejs-fawkes-path) | 🟢 all passed | 9/9 | 2026-12-21T22:37:20Z |
| pipeline (python-fawkes-path) | 🟢 all passed | 9/9 | 2026-12-21T22:38:52Z |
| progressive-delivery | 🟢 all passed | 7/7 | 2026-12-21T22:39:04Z |
| resources (java-fawkes-path) | 🟢 all passed | 5/5 | 2026-12-21T22:38:08Z |
| resources (nodejs-fawkes-path) | 🟢 all passed | 5/5 | 2026-12-21T22:37:22Z |
| resources (python-fawkes-path) | 🟢 all passed | 7/7 | 2026-12-21T22:38:55Z |
| security (java-fawkes-path) | 🟢 all passed | 4/4 | 2026-12-21T22:38:13Z |
| security (nodejs-fawkes-path) | 🟢 all passed | 4/4 | 2026-12-21T22:37:28Z |
| security (python-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-21T22:39:03Z |

## Nightly suites

One row per suite and environment, from each suite's newest `reports/suite-<suite>-<environment>-*.json`
(#3417). A suite with no report shows no data, never green. The last column marks the last 7 nights,
oldest first (🟢 passed, 🔴 failed or tested nothing, ⚪ no run); the weekly acceptance suite gets one mark.

| Suite | Environment | Result | Passed | Failed | Skipped | Run | Finished | Last 7 nights |
|---|---|---|---|---|---|---|---|---|
| golden-path-verification | staging | 🟢 passed | 126 | 0 | 0 | [run](https://github.com/paruff/fawkes/actions/runs/50916167369) | 2026-12-21T22:39:22Z | ⚪⚪⚪⚪⚪⚪🟢 |
| aks-smoke | staging | 🔴 failed | 39 | 1 | 0 | [run](https://github.com/paruff/fawkes/actions/runs/50905956829) | 2026-12-21T21:42:43Z | ⚪⚪⚪⚪⚪⚪🔴 |
| release-gate-lan | — | ⚪ no data | | | | | never | |
| lan-smoke-report | — | ⚪ no data | | | | | never | |
| golden-path-acceptance | — | ⚪ no data | | | | | never | |
| member-journeys | — | ⚪ no data | | | | | never | |

## What this replaces

Prior to this, `docs/BACKLOG.md`'s per-phase status tables were hand-typed and
drifted from reality in both directions (see the Phase 2 audit this file's
generation was born from). This page is the single source of truth for
"is it actually working right now" - `BACKLOG.md` should link here, not
duplicate a status claim.
