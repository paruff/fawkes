# Plan: remove the nps, anomaly-detection and ai-code-review services

**Status:** Approved 2026-12-23; all three batches merged and verified (see the last Progress entry). The owner decided to delete all three and chose the defaults for the three questions
below. **Traces to:** handoff item B4 (which legacy services are needed before 1.0) and A2 (the Trivy failures
that these pipelines keep producing). Repo facts below were read on `main` at `ec2a55767` on 2026-12-23.

## Why

None of the three is deployed. `anomaly-detection` and `ai-code-review` have an Argo CD Application only in
`platform/apps-deferred/`, which no sync reads; `nps` has Kubernetes manifests under `services/nps/k8s/` and no
Application at all. `fawkes-dev-aks` has no Application or Deployment for any of them (read 2026-12-23). No criterion in
the delivery spec, the roadmap or the PRD names them. Their image pipelines still build and push images and still fail
Trivy on HIGH findings (starlette, setuptools), and their GitOps steps would edit manifests that no cluster reads.
Nothing deployed calls them: the only runtime reference is `platform/apps-deferred/devex-survey-automation`, which
points at `nps-service` and is itself deferred. Space Metrics' `space_nps_score` is its own metric, not this service.

## What goes, per service

| Group | nps | anomaly-detection | ai-code-review |
| --- | --- | --- | --- |
| `services/<name>/` (files, lines) | 28, 3,319 | 22, 3,783 | 34, 3,984 |
| of which its own tests | 5 files | 6 files | 6 files |
| Pipeline | `nps-ci.yml` | `anomaly-detection-ci.yml` | `ai-code-review-ci.yml` |
| Argo CD Application | none | `platform/apps-deferred/anomaly-detection-application.yaml` | `platform/apps-deferred/ai-code-review-application.yaml` |
| Backstage catalog | entries in `services/catalog-config.yaml` and `services/location.yaml` | same | same |
| Other | `.gitleaks.toml` allowlist for `DEPLOYMENT.md`; no validate script (see the correction in Progress) | `scripts/validate-at-e2-009.sh`; `tests/chaos/inject-high-error-rate.sh` | `.gitleaks.toml` allowlist for `prompts/security.txt`; `scripts/validate-at-e2-007.sh`; `tests/acceptance/run-test.sh` |
| Docs | mentions in `ARCHITECTURE`, `KNOWN_LIMITATIONS`, `METRICS` | same | same, and `API_SURFACE`, a runbook |

Shared files that need one line each: the exclusion regex in `.github/workflows/service-python-tests.yml`, the
`Makefile` and `scripts/README.md` entries for the validate scripts, and `platform/apps-deferred/README.md`.

## What stays

- The published images at `ghcr.io/paruff/{nps,anomaly-detection,ai-code-review}`. Packages are not deleted.
- Git history: every removal can be undone with `git revert`.
- Historical plans under `docs/ai-sdlc/`, `docs/archive/`, `CHANGELOG.md` and `data/issues/epic2.json` (not edited by
  hand, `AGENTS.md` section 3).
- The `space_nps_score` metric, its dashboards and alert rules.

## Where this meets the contract (`AGENTS.md` sections 6 to 8)

- **Deleting tests.** Each service's own tests go with it. That is removing a service, not hiding a failure, and the
  owner asked for it, but it is a "must never" item, so it is stated here for the owner to confirm.
- **Over 400 lines.** Each removal is about 3,300 to 4,000 lines, so each PR is blocked until a human applies
  `large-pr-approved`. Splitting each into PRs under 400 lines would take about ten per service for no benefit.
- **Workflows, Argo CD Application manifests and Backstage catalog descriptors** change, which the owner approved by
  asking for the deletion; each PR says so.

## Questions for the owner (answered 2026-12-23: all defaults)

1. **The AI observability dashboard.** `tests/unit/test_ai_observability_dashboard.py` reads
   `services/anomaly-detection/ui/timeline.html` and its routes, and the dashboard and its README point at the service.
   Removing `anomaly-detection` means rewriting that test to cover only `smart-alerting`, or removing the dashboard.
   Which? (Default here: keep the dashboard, drop the anomaly parts of the test and say so.)
2. **`large-pr-approved`.** Will the owner apply the label to the three removal PRs?
3. **The validate scripts.** Delete `validate-at-e2-007`, `e2-009`, `e2-010` and `e3-002` with their services
   (default), or keep them for the day a service comes back?

## Batches (each its own PR; a code PR edits its row)

| Batch | Delivers | Issue |
| --- | --- | --- |
| 1 | `nps` removed: service, pipeline, catalog entries, allowlist, docs lines; done, see Progress | to open |
| 2 | `ai-code-review` removed, same pieces | to open |
| 3 | `anomaly-detection` removed, after question 1 | to open |

## Verification Strategy

- **Before each batch, red first:** a unit test lists the removed service names and asserts that no file outside
  `docs/archive/`, `docs/ai-sdlc/`, `CHANGELOG.md` and `data/issues/` names them as a path, workflow, Application or
  catalog entry. It fails on `main` and passes after the removal.
- `git grep -n "services/<name>\|<name>-ci"` outside those excluded paths is empty after each batch.
- The unit and bats suites pass, and so do `actionlint` and the catalog checks (`services/catalog-config.yaml` and
  `location.yaml` agree with the remaining services).
- The three remaining service pipelines (`smart-alerting`, `space-metrics`, `dora-metrics`) stay green on main after the
  merge, and `service-python-tests.yml` still lists every service that remains.
- `fawkes-dev-aks` shows no change: `kubectl --context fawkes-dev-aks -n argocd get applications` has the same entries
  before and after (read-only).

## Rollback

`git revert <merge commit>` brings back the service, its workflow and its catalog entries. Images are untouched.

## Progress

- 23 Dec 2026: plan written. The owner chose the default for each question: keep the AI observability dashboard and
  drop the anomaly parts of its test (question 1); the owner applies `large-pr-approved` to each removal PR (question 2);
  delete the four validate scripts with their services (question 3). The owner also confirmed that each service's own
  tests are deleted with it.
- 23 Dec 2026, correction: the table above listed `validate-at-e2-010.sh` and `validate-at-e3-002.sh` for `nps`. They only
  mention NPS: `e2-010` validates the Feedback Analytics Dashboard and `e3-002` the SPACE framework in the deployed
  `space-metrics`. Neither is an `nps` script and neither is deleted. `validate-at-e2-007.sh` (AI Code Review Bot) does
  belong to `ai-code-review` (batch 2). `validate-at-e2-009.sh` validates the AI observability dashboard, which stays
  (question 1), so batch 3 decides whether it stays too.
- 23 Dec 2026, batch 1 (`nps`): `tests/unit/test_removed_services.py` failed first (the service folder and 7 references
  to `services/nps` or `nps-ci`), and passes after the removal. Removed: `services/nps/` (28 tracked files, 3,319 lines,
  5 of them tests), `nps-ci.yml`, the catalog entry and location line, `nps`
  from the exclusion regex in `service-python-tests.yml`, and the untrue "With NPS Service" section of the SPACE guide
  (`space-metrics` never read `NPS_SERVICE_URL`). The caller count in `test_ghcr_push_token.py` went from six to five.
  Left alone: `devex-survey-automation` still points at `nps-service` (deferred, not deployed) and the `space_nps_score`
  dashboards. Unit suite: 1674 passed.
  The three `.gitleaks.toml` allowlist lines for `DEPLOYMENT.md` stay: CI scans all of git history, and commit 8d09c54
  still holds the flagged example, so removing them failed Security Scanning. The guard test now checks they stay. The same
  holds for the `ai-code-review` prompt entries in batch 2.
- 23 Dec 2026, batch 2 (`ai-code-review`): `test_removed_services.py` failed first for `ai-code-review`, and passes after the
  removal. Removed: `services/ai-code-review/` (34 files), `ai-code-review-ci.yml`, `validate-at-e2-007.sh` with its
  Makefile target and the `AT-E2-007` case in `tests/acceptance/run-test.sh`, the deferred Argo CD Application, the catalog
  entry and location line, the AI Code Review section of `API_SURFACE.md`, and the service from the service lists in
  `ARCHITECTURE.md` and `KNOWN_LIMITATIONS.md` (17 to 15; batch 1 had left `nps` in those lists, removed here too). The
  four `prompts/security.txt` entries in `.gitleaks.toml` stay, for the reason in batch 1. Caller count is now four.
  Unit suite: 1674 passed.
- 23 Dec 2026, batch 3 (`anomaly-detection`): `test_removed_services.py` failed first for `anomaly-detection`, and passes after
  the removal. Removed: `services/anomaly-detection/` (22 files), `anomaly-detection-ci.yml`, `validate-at-e2-009.sh` with its
  Makefile target and the `AT-E2-009` case in `tests/acceptance/run-test.sh` (it checked the service and its timeline UI),
  the deferred Argo CD Application, the catalog entry and location line, the chaos script's anomaly hint, and the service in
  the lists in `ARCHITECTURE.md`, `KNOWN_LIMITATIONS.md` and `METRICS.md` (15 to 14). Per question 1 the AI observability
  dashboard stays and its test now covers only `smart-alerting` (the annotation, timeline and image tests went with the
  service). Its anomaly panels are untouched and now show no data: nothing emits `anomaly_detection_*`; the dashboard README
  says so. Removing those panels is a follow-up the owner has not asked for. The caller count is now three. All three
  services are removed. Unit suite: 1667 passed.
- 23 Dec 2026, verification: all three batches are merged (#3631, #3633, #3654). On `main` at `a04ccf1b3`, which has all
  three, the checks passed (20 passed, 15 skipped, none failed), including Security Scanning and `validate-and-scan`.
  `git grep` for `services/<name>` and `<name>-ci` outside the history paths is empty; the three pipelines, both deferred
  Applications and the `e2-007` and `e2-009` scripts are gone, and `e2-010` and `e3-002` remain. The guard test passes
  (7) and `make test-unit` gave 1692 passed. Two things went wrong on the way, both from removing the `.gitleaks.toml`
  allowlist lines: #3631 merged with Security Scanning red and main stayed red until #3632 restored them. The rule, in
  batch 1: CI scans history, so those lines stay.
  Not checked: that the `ghcr.io/paruff/*` images still exist, that `devex-survey-automation` and the `space_nps_score`
  dashboards are intact, and that `fawkes-dev-aks` is unchanged (its Application list shows no entry for the three, but no
  snapshot was taken before). Local `make lint` shows SC2337 shellcheck warnings in three files the removal did not touch;
  they are not part of this work. CI on the newer main commits was still running when this was written.
