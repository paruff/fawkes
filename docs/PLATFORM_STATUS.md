# Platform Status

> **Machine-generated. Do not hand-edit.** Produced by `scripts/generate-platform-status.sh`
> from the latest `scripts/validate-golden-path-*.sh` reports. Regenerated nightly and
> on-demand by `.github/workflows/golden-path-verification.yml`.
>
> Last run: 2026-12-21T11:49:55Z — [workflow run](https://github.com/paruff/fawkes/actions/runs/50793761235)

| Plane | Status | Passed / Total | Last Checked |
|---|---|---|---|
| devex (java-fawkes-path) | 🟡 partial | 3/5 | 2026-12-21T11:47:39Z |
| devex (nodejs-fawkes-path) | 🟡 partial | 3/5 | 2026-12-21T11:48:24Z |
| devex (python-fawkes-path) | 🟡 partial | 3/5 | 2026-12-21T11:49:08Z |
| dora | 🟢 all passed | 2/2 | 2026-12-21T11:49:35Z |
| gitops (java-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-21T11:47:42Z |
| gitops (nodejs-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-21T11:48:27Z |
| gitops (python-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-21T11:49:10Z |
| observability (java-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-21T11:47:54Z |
| observability (nodejs-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-21T11:48:38Z |
| observability (python-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-21T11:49:21Z |
| pipeline (java-fawkes-path) | 🟢 all passed | 9/9 | 2026-12-21T11:47:57Z |
| pipeline (nodejs-fawkes-path) | 🟢 all passed | 9/9 | 2026-12-21T11:48:41Z |
| pipeline (python-fawkes-path) | 🟢 all passed | 9/9 | 2026-12-21T11:49:25Z |
| progressive-delivery | 🟢 all passed | 7/7 | 2026-12-21T11:49:36Z |
| resources (java-fawkes-path) | 🟢 all passed | 5/5 | 2026-12-21T11:47:59Z |
| resources (nodejs-fawkes-path) | 🟢 all passed | 5/5 | 2026-12-21T11:48:43Z |
| resources (python-fawkes-path) | 🟢 all passed | 7/7 | 2026-12-21T11:49:28Z |
| security (java-fawkes-path) | 🟢 all passed | 4/4 | 2026-12-21T11:48:04Z |
| security (nodejs-fawkes-path) | 🟢 all passed | 4/4 | 2026-12-21T11:48:49Z |
| security (python-fawkes-path) | 🟢 all passed | 8/8 | 2026-12-21T11:49:35Z |

## What this replaces

Prior to this, `docs/BACKLOG.md`'s per-phase status tables were hand-typed and
drifted from reality in both directions (see the Phase 2 audit this file's
generation was born from). This page is the single source of truth for
"is it actually working right now" - `BACKLOG.md` should link here, not
duplicate a status claim.
