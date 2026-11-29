# CI baseline

For #2397. Measured on 2026-11-28 from every run created 2026-10-29 to
2026-11-28, at `main` commit `c0973c48`.

## Totals

| Measure | Value |
|---|--:|
| Workflow files | 29 |
| Runner minutes, all runs (30 days) | 5,389 |
| PR pushes where CI ran | 152 |
| Median time from push to the last check finishing | 3.9 min |
| 90th percentile | 6.8 min |
| Median job names per PR push | 22 |

- **Runner minutes** are job durations added up, without GitHub's rounding up
  to whole minutes. The repository is public, so they cost nothing.
- **Median min** is first job start to last job end in a run.
- **Failed** is the share of finished runs that did not succeed. Cancelled and
  skipped runs are left out.
- **Runs** leaves out skipped runs and runs held as `action_required`, which
  start no job. 84 PR pushes had only held runs and CodeQL, and are not in the
  PR figures. `opencode` had 150 runs, all skipped.
- Reusable workflows have no runs of their own: their time is in the caller.
- **Required checks** (ruleset `main-protection`): `Pre-commit · Base` and
  `🔗 Artifact Chain`. No other check blocks a merge by rule.
- Dependabot, Pages and Copilot runs (about 120 min) are in the total but have
  no row.

## On pull requests and main

| Workflow | Triggers | Path filter | Runs | Failed | Median min | Runner min | Required | Protects |
|---|---|---|--:|--:|--:|--:|---|---|
| CodeQL | default setup: PR, push, weekly | none | 306 | 0% | 2.5 | 1510 | no | SAST: actions, java-kotlin, javascript-typescript, python, ruby. A repository setting, not a file |
| `idp-e2e-tests` | PR, push, every 6 h, manual | none | 383 | 2% | 3.0 | 1008 | no | A kind cluster applies storage, namespace policies, mcp-k8s-server and friction-bot, then health and smoke tests |
| `security-and-terraform` | PR, push | none | 257 | 1% | 3.5 | 909 | no | `terraform validate` per module, TFLint, gitleaks (blocks), Trivy vuln and misconfig (reports only) |
| `code-quality` | PR, push, manual | ignores `docs/**`, `**.md`; jobs gated by changed files | 232 | 6% | 1.8 | 753 | no | Ruff, mypy, pylint, unit tests (80% coverage), BDD, integration collect, ESLint, golangci-lint, shellcheck, shfmt, BATS, yamllint, Bandit, uFawkesPipe security scan |
| `pre-commit` | PR, push, manual | jobs gated by changed files | 257 | 1% | 1.6 | 480 | **yes** | The repo hooks on the changed range, including gitleaks, semgrep and the manifest checks. **`Pre-commit · Base` is required** |
| `artifact-chain` | PR, manual | none | 152 | 17% | 0.2 | 33 | **yes** | Code changes ship with a plan. **`🔗 Artifact Chain` is required** |
| `ci-pr-size` | PR, incl. label changes | none | 231 | 3% | 0.1 | 20 | no | Blocks over 400 lines without `large-pr-approved` |
| `ci-commit-lint` | PR | none | 154 | 0% | 0.1 | 13 | no | Conventional commit subjects, every commit |
| `main-ci-guard` | PR | none | 152 | 0% | 0.3 | 30 | no | No merge while `code-quality.yml` is red on main |
| `phase-completion-verification-check` | PR | none | 175 | 0% | 0.1 | 11 | no | Warns when a phase claim has no verification run link; never fails |

## Path-filtered

| Workflow | Triggers | Path filter | Runs | Failed | Median min | Runner min | Required | Protects |
|---|---|---|--:|--:|--:|--:|---|---|
| `service-python-tests` | PR, push | `services/**` | 43 | 21% | 2.9 | 250 | no | Ruff and pytest for every service with `requirements.txt`, except the six with their own pipeline or none |
| `platform-policy-ci` | PR, push | `platform/**`, policies | 60 | 0% | 0.5 | 19 | no | OPA/Conftest on manifests and Dockerfiles |
| `terraform-tests` | PR, push, manual | `infra/terraform/**`, `tests/terratest/**` | 18 | 0% | 1.7 | 39 | no | Terratest validation; cost estimate on PR; integration and E2E by hand only |
| `accessibility-testing` | PR, push, daily, manual | `design-system/**`, Backstage | 38 | 0% | 1.5 | 85 | no | axe and Lighthouse; files an issue on failure |
| `anomaly-detection-ci` | PR, push | its service | 5 | 60% | 3.6 | 16 | no | Calls the Python golden path |
| `ai-code-review-ci` | PR, push | its service | 5 | 60% | 0.3 | 2 | no | Calls the Python golden path |
| `nps-ci` | PR, push | its service | 0 | – | – | 0 | no | Calls the Python golden path |
| `smart-alerting-ci` | PR, push | its service | 0 | – | – | 0 | no | A hand copy of the Python golden path |

## Push, tag, schedule, comment

| Workflow | Triggers | Path filter | Runs | Failed | Median min | Runner min | Required | Protects |
|---|---|---|--:|--:|--:|--:|---|---|
| `release-please` | push, manual | none | 105 | 0% | 0.5 | 45 | no | Release PR and tags |
| `deploy` | push, manual | `docs/**`, `mkdocs.yml` | 55 | 0% | 0.6 | 35 | no | Publishes the docs site |
| `golden-path-verification` | daily, manual | none | 31 | 0% | 0.3 | 11 | no | Plane scripts against a cluster; green with no cluster (#2439) |
| `golden-path-acceptance-tests` | weekly, manual | none | 4 | 100% | 0.1 | 0 | no | The same plane scripts; red with no cluster |
| `build-mcp-k8s-server` | tag `mcp-k8s-server-v*` | tag | 0 | – | – | 0 | no | Builds and pushes that image |
| `opencode` | issue and review comments | command filter | 0 | – | – | 0 | no | Agent runs on request |
| `security-plane-adoption` | manual | none | 0 | – | – | 0 | no | Orchestrates the local security reusables |

## Reusable (no runs of their own)

| Workflow | Caller | Protects |
|---|---|---|
| `reusable-python-service-golden-path` | `workflow_call` from three service pipelines | Test, build, scan, SBOM, sign, GitOps bump |
| `reusable-sbom-generation` | golden path, smart-alerting, adoption, java-fawkes-path `@main` | Syft SBOM |
| `reusable-image-signing` | golden path, smart-alerting, adoption, java-fawkes-path `@main` | Cosign sign, attest, verify |
| `reusable-policy-enforcement` | platform-policy-ci, adoption | Conftest |
| `reusable-policy` | **none** (no caller in any paruff repo checked) | Older copy of policy enforcement |

## Overlap between workflows

Matched by what runs, not by name.

| Tool | Where | Verdict |
|---|---|---|
| gitleaks | security-and-terraform (whole tree), uFawkesPipe scan in code-quality, `Pre-commit · Base` (changed range) | The first two are duplicates when both run |
| Trivy vuln | security-and-terraform, uFawkesPipe scan | Duplicate; both report only |
| Trivy misconfig | security-and-terraform | Only copy |
| TruffleHog, `safety` | uFawkesPipe scan | Only copy |
| TFLint | security-and-terraform (all of `infra/`), `Pre-commit · Tool` (changed files) | Overlap on Terraform PRs |
| Ruff | code-quality (`ruff check .`), service tests, golden path, smart-alerting, pre-commit | The per-service runs repeat code-quality's |
| shellcheck | code-quality (all files), pre-commit (changed files) | Overlap, under 1 min |
| pytest | code-quality, service tests, golden path, e2e smoke | **Not duplicates**: different test directories |

## Other findings

- `terraform init` and `validate` take 151 s of the 210 s security job, on every
  PR. 10 of the 105 commits to main in the period touched Terraform.
- IDP E2E runs on every PR. 18 of the 105 commits touched what it deploys. Its
  scheduled "full E2E" step is a placeholder that does nothing.
- CodeQL's `java-kotlin` and `ruby` analyses took 649 min, to scan 10 Java files (5 in
  the sample app, 5 in `templates/java-service/skeleton`) and 1 InSpec Ruby
  file.
- paruff/java-fawkes-path calls `reusable-security-scanning.yml@main` from this
  repo, which no longer exists here.
- `docs/security-plane/` tells adopters to call `security-plane-adoption.yml`
  with `uses:`. It has no `workflow_call` trigger, so that cannot work.
- The golden path asks for `linux/arm64` but sets up no QEMU, and the runner's
  builder lists no `arm64`.
- The `anomaly-detection` and `ai-code-review` images have not built since
  2026-11-14 at the latest: `addgroup --gid 65534` fails in `Build & Push`.
  Nothing has run those pipelines on main since.
