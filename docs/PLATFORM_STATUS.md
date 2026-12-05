# Platform Status

> **Machine-generated. Do not hand-edit.** Produced by `scripts/generate-platform-status.sh`
> from the latest `scripts/validate-golden-path-*.sh` reports. Regenerated nightly and
> on-demand by `.github/workflows/golden-path-verification.yml`.
>
> Last run: 2026-12-05T03:01:45Z — [workflow run](https://github.com/paruff/fawkes/actions/runs/47470832439)

| Plane | Status | Passed / Total | Last Checked |
|---|---|---|---|
| devex | 🟢 all passed | 3/3 | 2026-12-05T03:01:13Z |
| dora | 🟢 all passed | 2/2 | 2026-12-05T03:01:14Z |
| gitops | 🟢 all passed | 8/8 | 2026-12-05T03:01:16Z |
| observability | 🟢 all passed | 8/8 | 2026-12-05T03:01:32Z |
| pipeline | 🟢 all passed | 9/9 | 2026-12-05T03:01:35Z |
| progressive-delivery | 🟢 all passed | 7/7 | 2026-12-05T03:01:35Z |
| resources | 🟡 partial | 6/7 | 2026-12-05T03:01:39Z |
| security | ⚪ no data | — | never |

## What this replaces

Prior to this, `docs/BACKLOG.md`'s per-phase status tables were hand-typed and
drifted from reality in both directions (see the Phase 2 audit this file's
generation was born from). This page is the single source of truth for
"is it actually working right now" - `BACKLOG.md` should link here, not
duplicate a status claim.
