# Platform Status

> **Machine-generated. Do not hand-edit.** Produced by `scripts/generate-platform-status.sh`
> from the latest `scripts/validate-golden-path-*.sh` reports. Regenerated nightly and
> on-demand by `.github/workflows/golden-path-verification.yml`.
>
> Last run: 2026-12-21T20:29:06Z — [workflow run](https://github.com/paruff/fawkes/actions/runs/50891980138)

| Plane | Status | Passed / Total | Last Checked |
|---|---|---|---|
| devex | ⚪ no data | — | never |
| dora | ⚪ no data | — | never |
| gitops | ⚪ no data | — | never |
| observability | ⚪ no data | — | never |
| pipeline | ⚪ no data | — | never |
| progressive-delivery | ⚪ no data | — | never |
| resources | ⚪ no data | — | never |
| security | ⚪ no data | — | never |

## Nightly suites

One row per suite and environment, from each suite's newest `reports/suite-<suite>-<environment>-*.json`
(#3417). A suite with no report shows no data, never green.

| Suite | Environment | Result | Passed | Failed | Skipped | Run | Finished |
|---|---|---|---|---|---|---|---|
| golden-path-verification | — | ⚪ no data | | | | | never |
| aks-smoke | staging | 🔴 failed | 39 | 1 | 0 | [run](https://github.com/paruff/fawkes/actions/runs/50891852559) | 2026-12-21T20:28:43Z |
| release-gate-lan | — | ⚪ no data | | | | | never |
| lan-smoke-report | — | ⚪ no data | | | | | never |
| golden-path-acceptance | — | ⚪ no data | | | | | never |
| member-journeys | — | ⚪ no data | | | | | never |

## What this replaces

Prior to this, `docs/BACKLOG.md`'s per-phase status tables were hand-typed and
drifted from reality in both directions (see the Phase 2 audit this file's
generation was born from). This page is the single source of truth for
"is it actually working right now" - `BACKLOG.md` should link here, not
duplicate a status claim.
