# Plan: Stale OpenSearch references after the move to Loki

**Traces to:** fawkes#2642, ADR-035
(`docs/adr/ADR-035 Log Storage Migration from OpenSearch to Loki.md`)

## Context

Log storage moved from OpenSearch to Loki (ADR-035) and the OpenSearch apps are
parked in `platform/apps-deferred/`. #2643 applied the DataHub decision (option A:
parked) and replaced the live OpenSearch references with Loki. This plan closes
the issue: it fixes the one reference #2643 missed and records why the remaining
matches are intentional, so the acceptance grep is auditable.

## Changes

1. **`platform/apps/README.md`** — DataHub's Application moved to
   `platform/apps-deferred/datahub/` in #2643, but the directory tree still listed
   `datahub/` and the Data & AI table still linked it as a live app, pointing at a
   path that no longer exists. Drop both and add the parked note already used for
   other retired components (DevLake).

Nothing else changes. Every other `opensearch` match outside the issue's excluded
paths is intentional:

| File | Why it stays |
| ---- | ------------ |
| `.gitleaks.toml` | allowlist entry for a string that exists only in git history (CI scans history) |
| `platform/observability/gcp/logging/log-sinks.tf` | `moved { from = google_pubsub_subscription.opensearch }` — the old Terraform **state address**; deleting it breaks the state migration |
| `platform/apps/loki/loki-application.yaml` | comments comparing Loki's settings to the OpenSearch ones they replace |
| `platform/apps/fluent-bit/README.md`, `docs/BACKLOG.md` #1737, `docs/ai-sdlc/version-currency/inventory.md` | ADR links / "replaced by Loki, deferred" notes |
| `docs/data-platform/datahub-overview.md`, `extensions/data-platform/README.md`, `extensions/data-platform/datahub/validate-datahub.sh`, `tests/acceptance/README.md`, `tests/bdd/*` | "parked (#2642), needs an Elasticsearch-compatible search backend" notes |
| `docs/observability/centralized-logging.md`, `docs/ai-sdlc/retire-fluentbit-otel-migration/plan.md` | ADR links |
| `audit/`, `docs/validation/`, `docs/superpowers/specs/`, `reports/` | dated historical records (audits, validation runs, design specs) — rewriting them would falsify the record |
| `data/issues/*.json` | historical issue-generation input; must not be hand-edited (issue rule) |

## Verification Strategy

| Criterion | Evidence | How |
| --------- | -------- | --- |
| Acceptance grep shows only intentional mentions | the list above is exactly what the command prints | `git grep -il opensearch -- . ':!platform/apps-deferred' ':!docs/archive' ':!docs/adr' ':!CHANGELOG.md'` |
| No live app config references OpenSearch | command prints nothing | `git grep -il opensearch -- platform/apps ':!platform/apps/fluent-bit' ':!platform/apps/loki'` |
| DataHub is not advertised as a live app | `platform/apps/README.md` has no `datahub/` link and carries the parked note | `grep -n 'datahub' platform/apps/README.md` |
| Markdown/lint/secret checks pass | pre-commit hooks pass on the changed file | `pre-commit run --files platform/apps/README.md` |
| Whole-tree pre-commit | all hooks pass except `skill-lint`, which fails identically on `main` (allowlisted skills, untouched by this diff) | `pre-commit run --all-files` |
| Artifact chain intact | this plan ships in the same diff | `bash scripts/check-artifact-chain.sh origin/main HEAD` |
| Commit message | Conventional Commits hook passes | pre-commit `commit-msg` |

## Rollback

`git revert` the PR. It only edits documentation; no manifest, state or runtime
behaviour is affected.
