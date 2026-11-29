# CI jobs against uFawkesPipe

For #2397. Checked against uFawkesPipe `v2.0.1` (`93650e69`). Fawkes pins
`v1.16.0-beta.1` (`271154e5`). Numbers behind this are in
[`baseline.md`](baseline.md).

## Moving the pin from v1.16.0-beta.1 to v2.0.1

Only two reusables are called. One caller needs a changed input.

| Reusable | What changed | Effect on Fawkes |
|---|---|---|
| `reusable-main-ci-guard` | New `judge-head` and `fallback-check-name` inputs, off by default; asks for `checks: read` | None: the caller already grants `checks: write` |
| `reusable-security-scanning` | Trivy 0.74.0 to 0.76.2, installed directly; TruffleHog and SARIF upload updated | The filesystem scan now treats `severity-threshold` as an exact list, even for SARIF, so `code-quality` must name every severity instead of `LOW`. It also ignores `fail-on-critical` ([uFawkesPipe#322](https://github.com/paruff/uFawkesPipe/issues/322)); `code-quality` passes `false`. The filesystem scan no longer runs Trivy's secret scanner (gitleaks and TruffleHog still run). Image scans are unchanged |

The `.pre-commit-config.yaml` hook `rev` moves in the same change.

## Every job

**Reusable** = calls uFawkesPipe now or can today. **Local** = stays, with the
reason. **Upstream** = local until the linked issue is done.

| Workflow: job | Mark | Reason or issue |
|---|---|---|
| main-ci-guard: Main CI Gate | Reusable | `reusable-main-ci-guard`; passes `workflow-id` only |
| platform-policy-ci: DORA job start, job finish | Remove | The called workflow logs `job-start`/`job-finish` with the SHA itself |
| main-ci-guard: DORA job start, job finish | Upstream | [#329](https://github.com/paruff/uFawkesPipe/issues/329): the guard logs no SHA and has no timeout |
| code-quality: Security Scanning | Reusable | `reusable-security-scanning`; `scan-path: .`, `severity-threshold: LOW`, `fail-on-critical: false` |
| golden path, smart-alerting: Security Scan | Reusable | `reusable-security-scanning`; `scan-type: vulnerabilities` with `image-ref` and its own SARIF category |
| anomaly-detection-ci, ai-code-review-ci, nps-ci: golden-path | Upstream | [#326](https://github.com/paruff/uFawkesPipe/issues/326); each only calls the local golden path |
| golden path, smart-alerting: SBOM, Sign & Attest | Upstream | [#326](https://github.com/paruff/uFawkesPipe/issues/326) |
| code-quality: Security Scanning Status (Bandit) | Local | No reusable runs Bandit. Its three other steps only check that the security workflow, the pre-commit config and its gitleaks hook exist; they stay |
| security-and-terraform: Trivy, gitleaks | Upstream | [#323](https://github.com/paruff/uFawkesPipe/issues/323): misconfig and skip-dirs |
| security-and-terraform: Terraform, TFLint | Upstream | [#324](https://github.com/paruff/uFawkesPipe/issues/324) |
| terraform-tests: all jobs | Local | Terratest of Fawkes modules |
| pre-commit: all jobs | Upstream | [#327](https://github.com/paruff/uFawkesPipe/issues/327). `reusable-preflight` runs `--all-files`, and would rename a required check |
| ci-pr-size | Upstream | [#327](https://github.com/paruff/uFawkesPipe/issues/327): preflight only warns, Fawkes blocks |
| ci-commit-lint | Local | Preflight could do it, but only together with the other pre-commit work in #327 |
| code-quality: Python Lint & Test | Upstream | [#327](https://github.com/paruff/uFawkesPipe/issues/327) for `ruff format`. `reusable-tests` has no mypy, pylint or coverage comment |
| code-quality: shell, YAML, TypeScript, Go lint | Upstream | [#327](https://github.com/paruff/uFawkesPipe/issues/327): `reusable-lint` is one call for all languages, so adopt it once Python fits |
| code-quality: BDD, integration collect, BATS | Local | Fawkes test suites |
| code-quality: detect changes, summary | Local | Glue for the jobs above |
| service-python-tests: all jobs | Local | `reusable-tests` takes one test command, not a per-service matrix |
| platform-policy-ci, reusable-policy-enforcement | Upstream | [#325](https://github.com/paruff/uFawkesPipe/issues/325) |
| reusable-sbom-generation, reusable-image-signing | Upstream | [#326](https://github.com/paruff/uFawkesPipe/issues/326) |
| golden path: Test, Build, Update GitOps (and the smart-alerting copy) | Upstream | [#326](https://github.com/paruff/uFawkesPipe/issues/326) |
| build-mcp-k8s-server | Upstream | [#326](https://github.com/paruff/uFawkesPipe/issues/326) |
| artifact-chain | Local | A copy synced from the suite template |
| phase-completion-verification-check | Local | A Fawkes rule (`AGENTS.md` §9) |
| idp-e2e-tests | Local | Deploys Fawkes manifests |
| golden-path-verification, golden-path-acceptance-tests | Local | Fawkes plane scripts |
| accessibility-testing | Local | Fawkes design system |
| deploy, release-please, opencode | Local | No reusable for them |
| security-plane-adoption | Remove | See the plan, item 8 |
| reusable-policy | Remove | No caller |

CodeQL is a repository setting, so it has no mark.

## Reusables Fawkes does not call

| Reusable | Why not |
|---|---|
| `reusable-preflight` | See #327 |
| `reusable-lint` | Runs `black`; Fawkes uses `ruff format` (#327) |
| `reusable-tests` | One Python command and Compose tiers; Fawkes tests on Kubernetes |
| `reusable-build` | Validates observability config; builds no image (#326) |
| `reusable-dependency-review` | Fits as is. It would add a check, so it is not part of making CI leaner |
| `reusable-rollback` | Rolls back over SSH; Fawkes rolls back through Argo CD |
