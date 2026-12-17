# Plan: golden-path-verification runs for every golden path, not only Python

Traces to AC-BETA-02 (#2992), epic #1805. The owner approved on 2026-12-17: a matrix that includes Java and room for more languages, and scripts that take the service as a parameter.

`golden-path-verification` has no inputs, and its planes name `python-fawkes-path` in about 40 places across 8 scripts. A dispatch cannot verify `nodejs-fawkes-path`, which is the exit criterion of #2992. Read from `main` on 2026-12-17: only `progressive-delivery` and `dora` take an override fully; `devex`, `observability`, `pipeline`, `resources` and `security` hard-code Python; `gitops` overrides the repo but not the Application, Rollout or image.

## Design

**Decided 2026-12-17 (owner): option 1, the matrix, and platform checks run once** (in the Python leg only). The rest of this section is the reasoning.

**One variable, one helper.** `GOLDEN_PATH_SERVICE` (default `python-fawkes-path`, so nothing changes until the workflow sets it). `scripts/lib/golden-path-service.sh` derives from it: the app repo `paruff/<svc>`, the gitops repo `paruff/<svc>-gitops`, the image `ghcr.io/paruff/<svc>`, the Rollout and the Argo CD Application `<svc>-<namespace>`. A script that needs something else still accepts its own override (`GITOPS_REPO`, `ROLLOUT_NAME`, ...).

**Workflow shape, three options.**

1. **Matrix, one job per service, plus one publish job (recommended).** `strategy.matrix.service: [python-fawkes-path, java-fawkes-path, nodejs-fawkes-path]`, `fail-fast: false`. Each leg uploads its reports as an artifact. A final `publish` job (`needs: verify`, `if: always()`) downloads them, builds `PLATFORM_STATUS.md`, force-pushes `platform-status` once, and fails if any leg failed. A new language is one list entry.
2. **Loop inside the one job.** Smallest diff, but one slow service delays the rest and the job log mixes services.
3. **Dispatch input `service`, nightly keeps Python.** Smallest of all, but Java and Node.js are never verified unless someone dispatches them.

**Reports.** Today `golden-path-<plane>-validation-<timestamp>.json` and the aggregator keeps the latest per plane, so services would overwrite each other. Name them `golden-path-<plane>-<service>-validation-<timestamp>.json` and make the aggregator group by service. `PLATFORM_STATUS.md` gets one table per service.

**Platform planes run once.** `pipeline`, `resources` and `security` mix platform checks (Tekton, dora-metrics, smart-alerting) with workload checks. A matrix would repeat the platform checks per service. Keep them in the `python-fawkes-path` leg only unless the owner prefers a separate `platform` job.

## Batches (each its own PR, under 400 lines, test first)

| # | Change | Test that goes red first |
| --- | --- | --- |
| 1 | This plan. Docs only | none |
| 2 (done in the PR that edits this row) | `scripts/lib/golden-path-service.sh`, and `gitops`, `devex` and `observability` use it. `observability` generates traffic through the API server's service proxy (`<svc>:http`) instead of `exec python3` on :8000, which only worked for Python | a table-driven test that sources the helper for each service and checks every derived name; a test that no converted script still names `python-fawkes-path` outside the default |
| 3 (done in the PR that edits this row) | `pipeline`, `resources`, `security` use it; report names carry the service; `generate-platform-status.sh` groups by service | the same no-literal test; an aggregator test over fixture reports for two services |
| 4 (done in the PR that edits this row) | The workflow: matrix, per-leg artifacts, one publish job (**needs the owner's approval**, `.github/workflows/`) | `test_golden_path_verification_workflow.py` gains: matrix lists the three services, `fail-fast: false`, the publish job needs `verify` and still runs `if: always()`, the job fails when any leg failed First run (2026-12-17, run 50051762818): java and nodejs legs failed at once because the helper failed under `set -e`; fixed in a follow-up PR, with a test that sources it under `set -euo pipefail`. |
| 5 (resolved 2026-12-17, no code change) | Checked live: both `_by_app` series exist for `nodejs-fawkes-path-staging` and `-prod`, labelled `name` (the Argo CD app, one per environment), not `app`. The earlier "no series" came from querying `app="nodejs-fawkes-path"`, and from asking before the first syncs had landed | `dora:deployment_frequency:rate30d_by_app{name=~"nodejs-fawkes-path.*"}` returns 0.10 (prod) and 0.067 (staging); change failure rate returns 0 for both |
| 6 (found by the first matrix run, 2026-12-17) | Traces: the nodejs and java legs fail the observability plane's Tempo check because only the python golden path sends traces. Node.js: OpenTelemetry SDK in `src/tracing.js`, started before express. Java: the OpenTelemetry Java agent in the image (pinned, checksum-verified). Reference repos change first (nodejs-fawkes-path#7, java-fawkes-path#9), then `templates/` and the java snapshot in `tests/fixtures/` follow. The java template and snapshot also move to the reference's Spring Boot 4.2.0 (latest release), so the snapshot is refreshed in full | `tests/unit/test_template_tracing.py` (red before); the skeleton's `tracing.test.js` rendered and run; after the images deploy, `observability (nodejs-fawkes-path)` and `observability (java-fawkes-path)` read 8/8 in a golden-path-verification run |

## Do not

- Change what the Python leg checks. Its nightly result must be byte-for-byte the same before and after batch 2 and 3 (same reports, same names apart from the service segment).
- Apply anything to a cluster. Every plane is read-only.
- Weaken a plane so a new service passes. If Java or Node.js fails a plane for a real reason, that is a finding.

## Verification Strategy

- Batches 2 and 3: the new unit tests red first, then green; `pytest tests/unit` passes; `bash scripts/validate-golden-path-<plane>.sh` with no variable set gives the same pass and fail lines for `python-fawkes-path` as `main` does (diff the two outputs, paste it in the PR).
- With `GOLDEN_PATH_SERVICE=nodejs-fawkes-path`, the converted planes name the Node.js Application, Rollout, image and gitops repo in every message (grep the output for `python-fawkes-path`: none).
- Batch 4: after merge, dispatch `golden-path-verification`; the run shows three legs and one publish job, `platform-status` has a table per service, and breaking one leg on purpose (point it at a service that does not exist) fails the run while the other two legs still report. Link the run on #2992.
- Batch 5: `dora:deployment_frequency:rate30d_by_app{name=~"nodejs-fawkes-path.*"}` returns a value in live Prometheus (done 2026-12-17; the label is `name`, one series per environment).
- Exit for #2992's third criterion: a `golden-path-verification` run with the `nodejs-fawkes-path` leg green, linked on the issue.
