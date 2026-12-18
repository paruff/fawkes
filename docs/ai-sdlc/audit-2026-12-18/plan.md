# Plan: verified fixes from the 2026-12-18 repository audit

Checked against the local `main` tree at `b0b094e` (`origin/main` is 26 commits ahead, but none of those commits touch the files cited below). Most findings describe work already merged or deliberate, documented tradeoffs; only a few small fixes remain.

## Verification

| #  | Finding                                         | Verdict               | Evidence                                                                                                                                                                                                 |
| -- | ----------------------------------------------- | --------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1  | Hooks are not installed                         | False                 | All five hooks exist in `.git/hooks/`. With `GIT_DIR`/`GIT_WORK_TREE` set, `scripts/shift-left.sh doctor` passes D1–D7 and `hooks-doctor` only reports `kustomize` missing from PATH. The failure is local: `.git/config` has `core.bare = true`. |
| 2  | No Terraform remote backend                     | Partly false          | `infra/azure/backend.tf:53` and `infra/azure-argocd/backend.tf:28` configure `azurerm`. Only `infra/aws/backend.tf:35-44` is local-by-design. `docs/KNOWN_LIMITATIONS.md` KL-01 is stale.                  |
| 3  | Bootstrap drift is invisible                    | Partly false          | `.github/workflows/detect-bootstrap-drift.yml`, `scripts/detect-drift.sh`, `scripts/detect-drift.jq` and `tests/unit/test_detect_drift.py` exist. KL-14 still says no reconciliation job exists. Applying a bootstrap change is still manual. |
| 4  | Argo CD is not scraped / DORA is dead           | False                 | `platform/apps/prometheus/prometheus-application.yaml:311-337` defines the three Argo CD `additionalServiceMonitors`, enforced by `tests/unit/test_argocd_metrics_scraped.py`. The stale hand-applied `platform/apps/prometheus/servicemonitors.yaml` is not deployed and has wrong selectors; its README command tells readers to `kubectl apply` it. |
| 5  | Lead time uses a pipeline-duration proxy        | Documented design     | `platform/apps/prometheus/rules/dora.yml:133-136` states the proxy and the missing commit-timestamp correlation; `shortcut:` is at line 51.                                                                |
| 6  | 17→2 monoliths are only scaffolds               | True, documented      | Both services serve only `/health`; KL-17 records this and points to ADR-039/#2116. Migration is an epic, not a bug fix.                                                                                   |
| 7  | Rework rate heuristic is a time-proximity proxy | Documented limitation | `scripts/weekly-metrics.sh:44-52` explains the upper-bound heuristic and when to add file-overlap. No code fix needed.                                                                                    |
| 8  | Render script ignores `helm.valuesObject`       | Already fixed         | `scripts/render-all-applications.sh:85-97` reads `valuesObject` when present. No test covers the branch yet (see #20).                                                                                    |
| 9  | kubeconform excludes `dora.yml`                 | Deliberate            | `.pre-commit-config.yaml:224-239` excludes Prometheus rule files; `.pre-commit-config.yaml:505` runs `promtool test rules`; `tests/unit/test_dora_rules_and_dashboards.py` checks rule sync.               |
| 10 | `argocd-repo-server` probe is too tight         | Already fixed         | `infra/terraform/argocd/values.yaml:110-111` sets `timeoutSeconds: 10`; Azure's `infra/azure-argocd/main.tf` uses that module. KL-16's remaining step is a CI apply, not code.                            |
| 11 | Azure backups protect nothing                   | True, documented      | `infra/azure/backup.tf` has vaults/policies but no backup instance or protected item; KL-22 says so. Needs an Azure backup design and human approval.                                                      |
| 12 | Trivy ignores unfixed CVEs                      | Documented tradeoff   | `platform/apps/tekton/golden-path-pipeline.yaml:453-469` carries the `--ignore-unfixed` rationale; KL-13 documents the policy.                                                                            |
| 13 | Duplicate Azure Terraform trees                 | True, documented      | KL-04 tracks BUG-8, but its claim that `.tfstate`/`.tfplan` files live in `infra/azure/` is stale: no state files are tracked and Azure roots use a remote backend.                                        |
| 14 | `dev-up.sh` has a default Grafana password      | Documented dev-only   | `scripts/dev-up.sh:29-30,126-130` warns it is dev-only and marks it `pragma: allowlist secret`. Not used in production paths.                                                                             |
| 15 | DORA metrics has no tests                       | False                 | `services/dora-metrics/tests/test_main.py` and `test_github_collector_query.py` cover the service and merged-PR query.                                                                                     |
| 16 | Logging is minimal                              | Not a defect          | Shared `services/common/fawkes_common/logging.py` is the repo standard; monoliths call it. Three services omit it (`analytics-dashboard`, `experimentation`, `mcp-k8s-server`), but that is optional cleanup, not an audit bug. |
| 17 | Makefile has too many targets                   | Weak / false count    | `grep -cE '^[a-zA-Z0-9_-]+:.*' Makefile` is 116, not 150+. Targets are mostly validation/smoke entry points; no functional defect.                                                                        |
| 18 | `extract-zip` accepted risk is unmonitored      | Partly valid          | KL-20 accepts the risk and says to monitor upstream, but `.github/dependabot.yml` has no `npm` ecosystem entry for `design-system/`.                                                                       |
| 19 | `prometheus-application.yaml` is 32K lines      | False size claim      | It is 748 lines (32 KB); DORA rules are duplicated from `rules/dora.yml`, but `tests/unit/test_dora_rules_and_dashboards.py` fails on record/alert drift. Refactoring the Application would need Argo CD review. |
| 20 | `render-all-applications.sh` has no test        | True                  | No test references the script; its `valuesObject` branch (#8) is currently uncovered.                                                                                                                    |

## Fixes to implement

### Task 1 — stale monitor file and doc corrections

1. Add a guard test in `tests/unit/test_argocd_metrics_scraped.py` that fails while the unapplied duplicate exists:
   - assert `platform/apps/prometheus/servicemonitors.yaml` does not exist;
   - assert `platform/apps/prometheus/README.md` does not tell readers to `kubectl apply -f platform/apps/prometheus/servicemonitors.yaml`.
2. Run `pytest -q tests/unit/test_argocd_metrics_scraped.py` and confirm the new test fails for that reason.
3. Delete `platform/apps/prometheus/servicemonitors.yaml` and remove its row/command from `platform/apps/prometheus/README.md`; point readers at the Argo CD monitors in `prometheus-application.yaml`.
4. Correct `docs/KNOWN_LIMITATIONS.md`:
   - KL-01: Azure roots use the `azurerm` backend; only the AWS root remains local (GAP-7).
   - KL-04: remove the local `.tfstate`/`.tfplan` claim; keep the module-migration tracking (BUG-8).
   - KL-14: note the existing scheduled drift detection and alerting; applying bootstrap changes is still manual.
   - KL-16: the values override is merged; the remaining step is the CI-gated apply and live verification.
5. Verify with `pytest -q tests/unit/test_argocd_metrics_scraped.py` and `pre-commit run markdownlint --files docs/KNOWN_LIMITATIONS.md platform/apps/prometheus/README.md`.

Suggested commits: `fix(observability): remove unapplied duplicate ServiceMonitor copy`, `docs(limitations): correct backend, drift and probe status`.

### Task 2 — regression test and maintain the `extract-zip` monitoring promise

1. Add `tests/unit/test_render_all_applications.py`:
   - copy `scripts/render-all-applications.sh` into a temporary repo root;
   - create a fixture `platform/apps/demo-application.yaml` using an `oci://` chart and `helm.valuesObject: {marker: sentinel}`;
   - put a fake `helm` on `PATH` that records the `-f` values file and exits 0;
   - assert the script passes and the recorded values contain `sentinel` (also cover a `helm.values` string case).
   - The test passes today; verify it fails if the `valuesObject` branch at lines 95-96 is temporarily removed, then restore the branch.
2. Run `pytest -q tests/unit/test_render_all_applications.py`.
3. Add an `npm` update entry for `/design-system` to `.github/dependabot.yml` (weekly, grouped patch updates, `chore` commit prefix, same cooldown/labels style as the other ecosystems).
4. Verify YAML parsing and `pre-commit run check-dependabot --files .github/dependabot.yml` (or `pre-commit run --files .github/dependabot.yml`).

Suggested commits: `test(scripts): cover valuesObject rendering in render-all-applications`, `ci(deps): monitor design-system npm dependencies with Dependabot`.

### Task 3 — local environment repair (not committed)

1. Repair the local Git config: `.git/config` currently sets `core.bare = true`, so `git rev-parse` and the doctor scripts see no work tree. Set it back to a non-bare work tree (`git config core.bare false`, or unset the key if needed) and confirm `git rev-parse --is-inside-work-tree` prints `true`.
2. Install `kustomize` so `scripts/hooks-doctor.sh` stops reporting it absent.
3. Run `scripts/hooks-doctor.sh` and `scripts/shift-left.sh doctor`; expect hooks present and D1–D7 ok.

## Verification Strategy

- **Task 1:** `pytest -q tests/unit/test_argocd_metrics_scraped.py` fails before the stale file and README command are removed, then passes with the guard test asserting `platform/apps/prometheus/servicemonitors.yaml` is absent and no README instructs applying it.
- **Task 1 docs:** `pre-commit run markdownlint --files docs/KNOWN_LIMITATIONS.md platform/apps/prometheus/README.md` passes; each KL correction is checked against `infra/*/backend.tf`, the drift workflow/scripts, and the chart values override.
- **Task 2:** `pytest -q tests/unit/test_render_all_applications.py` asserts the exact `-f` values passed to `helm` for both `helm.valuesObject` and `helm.values`; removing either branch in `scripts/render-all-applications.sh` fails its test.
- **Task 2 config:** `pre-commit run check-dependabot --files .github/dependabot.yml` validates the new `/design-system` npm entry, and `pre-commit run --files <changed>` passes all targeted hooks.
- **Task 3 local environment:** `scripts/shift-left.sh doctor` passes D1–D7 after `core.bare=false` and installing `kustomize`; `scripts/hooks-doctor.sh` is expected to still report pre-existing helm/yq version drift.

## Not planned (needs human/design approval)

- **KL-01 AWS backend:** provision S3 + DynamoDB and migrate AWS state (Terraform/infra change; requires a human reviewer).
- **KL-04 module migration:** BUG-8, requires wiring modules, state import, and CI-gated apply.
- **KL-22 backup enrollment:** needs an Azure backup design for AKS and human approval.
- **KL-16 live apply:** run the existing Terraform change through CI and verify Argo CD syncs.
- **KL-17 monolith migration:** tracked in #2116/ADR-039; not a small audit fix.
- **#16 logging cleanup:** adding logging to the three remaining services is optional and not part of this audit.
