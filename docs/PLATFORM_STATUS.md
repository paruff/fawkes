# Platform Status

> **Machine-generated. Do not hand-edit.** Produced by `scripts/generate-platform-status.sh`
> from the latest `scripts/validate-golden-path-*.sh` reports. Regenerated nightly and
> on-demand by `.github/workflows/golden-path-verification.yml`.
>
> Last run: 2026-12-19T03:03:42Z — [workflow run](https://github.com/paruff/fawkes/actions/runs/50435056516)

| Plane | Status | Passed / Total | Last Checked |
|---|---|---|---|
| devex (java-fawkes-path) | 🟡 partial | 3/5 | 2026-12-19T03:01:28Z |
| devex (nodejs-fawkes-path) | 🟡 partial | 3/5 | 2026-12-19T03:03:00Z |
| devex (python-fawkes-path) | 🟡 partial | 3/5 | 2026-12-19T03:02:13Z |
| dora | 🟢 all passed | 2/2 | 2026-12-19T03:02:41Z |
| gitops (java-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-19T03:01:31Z |
| gitops (nodejs-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-19T03:03:02Z |
| gitops (python-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-19T03:02:16Z |
| observability (java-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-19T03:01:43Z |
| observability (nodejs-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-19T03:03:13Z |
| observability (python-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-19T03:02:26Z |
| pipeline (java-fawkes-path) | 🟢 all passed | 9/9 | 2026-12-19T03:01:46Z |
| pipeline (nodejs-fawkes-path) | 🟢 all passed | 9/9 | 2026-12-19T03:03:16Z |
| pipeline (python-fawkes-path) | 🟢 all passed | 9/9 | 2026-12-19T03:02:30Z |
| progressive-delivery | 🟢 all passed | 7/7 | 2026-12-19T03:02:42Z |
| resources (java-fawkes-path) | 🟢 all passed | 5/5 | 2026-12-19T03:01:48Z |
| resources (nodejs-fawkes-path) | 🟢 all passed | 5/5 | 2026-12-19T03:03:18Z |
| resources (python-fawkes-path) | 🟢 all passed | 7/7 | 2026-12-19T03:02:33Z |
| security (java-fawkes-path) | 🟢 all passed | 4/4 | 2026-12-19T03:01:55Z |
| security (nodejs-fawkes-path) | 🟢 all passed | 4/4 | 2026-12-19T03:03:24Z |
| security (python-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-19T03:02:41Z |

## What this replaces

Prior to this, `docs/BACKLOG.md`'s per-phase status tables were hand-typed and
drifted from reality in both directions (see the Phase 2 audit this file's
generation was born from). This page is the single source of truth for
"is it actually working right now" - `BACKLOG.md` should link here, not
duplicate a status claim.
