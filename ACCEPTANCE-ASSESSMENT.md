# Acceptance Suite Assessment — Fawkes Platform

**Branch**: `opencode/acceptance-20261204`
**Date**: 2026-12-04
**Cluster**: AKS (`fawkes-dev-os335wqy.hcp.westeurope.azmk8s.io`)

---

## 1. Canonical Full-Suite Command

Based on `Makefile` and documentation:

| Command | Description | Status |
|---------|-------------|--------|
| `make test-bdd` | **Removed** — product Gherkin runs with each service (KL-19, `tests/acceptance/README.md`) | ❌ Removed |
| `make test-e2e-all` | `test-e2e-argocd` + `test-e2e-integration` | ✅ Active |
| `make validate-e0` | All Epic 0 validations (AT-E0-001, AT-E0-002) | ✅ Active |
| `make validate-e1` | All Epic 1 validations (AT-E1-001, 002, 003, 005, 006, 009, 012) | ✅ Active |
| `make validate-e2` | All Epic 2 validations (AT-E2-001 through 010) | ✅ Active |
| `make validate-e3` | All Epic 3 validations (AT-E3-001 through 012, except 011) | ✅ Active |
| `make test-all` | Unit + BATS + Integration (BDD deprecated) | ✅ Active |

**Full acceptance suite** = `make test-e2e-all` + `make validate-e0 validate-e1 validate-e2 validate-e3` + `make test-all`

---

## 2. Alpha / Beta Goals (from `docs/ai-sdlc/client-scale-delivery/spec.md`)

### Beta (Goal 1, six weeks, by 2027-01-08)

| Criterion | Description | Evidence Required |
|-----------|-------------|-------------------|
| **AC-BETA-01** | Self-serve delivery: non-maintainer scaffolds service from Fawkes template, pushes to `main`, service built/tested/scanned/signed/SBOM'd, synced to staging by ArgoCD, promoted to prod via reviewed PR | CI run, Tekton PipelineRun, ArgoCD sync, developer account on issue |
| **AC-BETA-02** | Golden paths: Python + adopter's language each have reference repo passing `golden-path-verification` on AKS; Backstage template scaffolds what reference repo runs | `golden-path-verification` workflow run on AKS |
| **AC-BETA-03** | Infrastructure from versioned releases: empty Azure subscription → AKS + Fawkes via tagged releases (Terraform modules, Helm charts, ArgoCD root app); CI-gated `terraform apply`, ArgoCD | Runbook + CI run |
| **AC-BETA-04** | SSO: team signs in to ArgoCD, Grafana, Backstage with GitHub identities; staging promotion by devs, prod promotion needs approver | Screenshots + run |
| **AC-BETA-05** | Real DORA metrics: DF, LT, CFR, TTR on dashboard per service from Fawkes recording rules; drift test has empty `KNOWN_UNPRODUCED_SERIES` | Grafana screenshot; `test_dashboard_series_are_produced` passes |
| **AC-BETA-06** | No known P0 security: #1797 closed, #2004 accepted (KL-20), no `CHANGE_ME_*` placeholders, secrets via Sealed/External Secrets | Security scan + credential audit |
| **AC-BETA-07** | Claims match reality: README, MILESTONES.md, VISION.md, DEPLOYMENT_STRATEGY.md describe Beta as built | Doc audit |

### Alpha (Prerequisite, via #1804)

| Item | Status |
|------|--------|
| #1797 (secrets sealing) | Closed |
| #1858 (clean `python-fawkes-path` run on AKS) | Open — dora-metrics was CrashLoopBackOff on 2026-11-30 |

---

## 3. Coverage Matrix: Existing Tests → Beta Criteria

### Existing Acceptance Tests (Validation Scripts)

| Test ID | Script | Tests → Maps to Beta Criteria |
|---------|--------|-------------------------------|
| **AT-E0-001** | `validate-at-e0-001.sh` | Code quality standards, linters, pre-commit, CI/CD gates, formatting, docs → **AC-BETA-07** (docs), **AC-BETA-06** (security scanning config) |
| **AT-E0-002** | `validate-at-e0-002.sh` | Script refactoring standards → **AC-BETA-07** (code quality) |
| **AT-E1-001** | `validate-plane-cluster.sh` | AKS cluster: 4+ nodes healthy, metrics, StorageClass, ingress, resource limits → **AC-BETA-01** (cluster prerequisite), **AC-BETA-03** (infra) |
| **AT-E1-002** | `validate-plane-gitops.sh` | ArgoCD: deployed, app-of-apps, auto-sync, rollback, UI accessible → **AC-BETA-01** (GitOps), **AC-BETA-02** (golden paths sync) |
| **AT-E1-003** | `validate-plane-portal.sh` | Backstage: deployed, catalog, scaffolder, templates → **AC-BETA-01** (portal), **AC-BETA-02** (templates), **AC-BETA-04** (SSO prerequisite) |
| **AT-E1-004** | `validate-golden-path-pipeline.sh` | Tekton golden-path CI/CD (Jenkins retired, ADR-036) → **AC-BETA-02** (golden paths) |
| **AT-E1-005** | `validate-plane-devsecops.sh` | DevSecOps: Trivy, Grype, SBOM, signed images, Sealed Secrets → **AC-BETA-01** (scan/sign/SBOM), **AC-BETA-06** (secrets) |
| **AT-E1-006** | `validate-plane-observability.sh` | Observability: kube-prometheus-stack, Prometheus scraping, Grafana dashboards → **AC-BETA-05** (metrics source), **AC-BETA-01** (observability) |
| **AT-E1-009** | `validate-plane-registry.sh` | Harbor container registry → **AC-BETA-01** (registry) |
| **AT-E1-012** | `tests/e2e/full-platform-test.sh` | Full Epic 1 workflow: clone → build → deploy → test (runs AT-E1-001..009) → **AC-BETA-01** (end-to-end) |
| **AT-E2-001..010** | `validate-at-e2-*.sh` | Epic 2 (Post-Beta: version currency, renovate, etc.) → N/A |
| **AT-E3-001..012** | `validate-at-e3-*.sh` | Epic 3 (Post-Beta: SLOs, chaos, rollback, etc.) → N/A |

### E2E Tests

| Test | Script | Maps to Beta Criteria |
|------|--------|----------------------|
| `test-e2e-argocd` | `tests/e2e/argocd-sync-test.sh` | ArgoCD sync health, app-of-apps → **AC-BETA-01**, **AC-BETA-02** |
| `test-e2e-integration` | `tests/e2e/run-e2e-integration-test.sh` | Scaffold → deploy → metrics (golden-path) → **AC-BETA-01**, **AC-BETA-02**, **AC-BETA-05** |

### Unit / Integration Tests (Fast Feedback)

| Suite | Command | Maps to Beta Criteria |
|-------|---------|----------------------|
| Python unit | `pytest tests/unit/` | Code quality, config validation → **AC-BETA-07** |
| BATS shell | `make test-bats` | Script correctness → **AC-BETA-07** |
| Terratest | `make terraform-test-*` | Terraform modules, Azure provisioning → **AC-BETA-03** |
| DORA rules | `make test-rules` | PromQL recording rules correctness → **AC-BETA-05** |

---

## 4. Coverage Gap Analysis

### Criteria with Strong Coverage (Existing Tests)

| Beta Criterion | Covering Tests | Gap |
|----------------|----------------|-----|
| **AC-BETA-01** (Self-serve delivery) | AT-E1-001, AT-E1-002, AT-E1-012, test-e2e-integration | **Partial** — tests GitOps + pipeline; missing: non-maintainer scaffolding from Backstage template, promotion PR review flow |
| **AC-BETA-02** (Golden paths) | AT-E1-002, AT-E1-003, test-e2e-integration, AT-E1-012 | **Partial** — tests Python + Java reference repos; missing: adopter's language (Node.js if not Java), template→repo parity check |
| **AC-BETA-03** (Versioned infra) | AT-E1-001, Terratest | **Partial** — tests cluster health; missing: CI-gated `terraform apply`, tagged release consumption, runbook execution |
| **AC-BETA-05** (Real DORA) | AT-E1-006, `make test-rules`, AT-E1-012 | **Strong** — rules tested, dashboards validated; missing: live dashboard screenshot evidence per service |
| **AC-BETA-06** (Security) | AT-E1-005, AT-E0-001 | **Partial** — scans + SBOM tested; missing: placeholder credential audit, Sealed/External Secrets verification per service |
| **AC-BETA-07** (Docs match) | AT-E0-001, AT-E0-002 | **Partial** — code quality docs checked; missing: README/MILESTONES/VISION/DEPLOYMENT_STRATEGY audit |

### Criteria with Weak / No Coverage

| Beta Criterion | Missing Tests |
|----------------|---------------|
| **AC-BETA-04** (SSO) | **No validation script exists** for: GitHub identity login to ArgoCD/Grafana/Backstage; RBAC roles (dev vs approver); staging vs prod promotion gates |
| **AC-BETA-01** (Non-maintainer flow) | No test that a **non-maintainer** scaffolds from Backstage, pushes, and promotes via PR review |
| **AC-BETA-02** (Template→repo parity) | No test that Backstage template output matches reference repo structure |
| **AC-BETA-03** (Runbook) | No test of the "empty subscription → AC-BETA-01" runbook |
| **AC-BETA-05** (Per-service DORA) | Dashboard shows aggregate; no test that each adopter service has its own DORA panel with data |
| **AC-BETA-06** (Placeholders) | No automated scan for `CHANGE_ME_*` or verification of Sealed/External Secrets per service |
| **AC-BETA-07** (Full doc audit) | No automated check that all four docs describe Beta as built |

---

## 5. Proposed Suite Expansion

### New Acceptance Tests to Add (Priority Order)

| ID | Test | Type | Beta Criterion | Rationale |
|----|------|------|----------------|-----------|
| **AT-BETA-04-01** | `validate-at-beta-04-sso.sh` | Validation script | AC-BETA-04 | **Critical gap** — no SSO validation at all |
| **AT-BETA-01-02** | `validate-at-beta-01-nonmaintainer.sh` | Validation script | AC-BETA-01 | Proves non-maintainer can ship without help |
| **AT-BETA-02-02** | `validate-at-beta-02-template-parity.sh` | Validation script | AC-BETA-02 | Ensures Backstage template output = reference repo |
| **AT-BETA-03-02** | `validate-at-beta-03-runbook.sh` | Validation script | AC-BETA-03 | Tests the "empty subscription → AC-BETA-01" runbook |
| **AT-BETA-05-02** | `validate-at-beta-05-per-service-dora.sh` | Validation script | AC-BETA-05 | Verifies each service has DORA panel with data |
| **AT-BETA-06-02** | `validate-at-beta-06-placeholders.sh` | Validation script | AC-BETA-06 | Scans for `CHANGE_ME_*`, verifies Sealed/External Secrets per service |
| **AT-BETA-07-02** | `validate-at-beta-07-doc-audit.sh` | Validation script | AC-BETA-07 | Automated check that 4 key docs describe Beta as built |

### New BDD Features to Add (for complex flows)

| Feature | Scenario | Beta Criterion |
|---------|----------|----------------|
| `scaffolding.feature` | Developer scaffolds Python service from Backstage template → gitops repo created → ArgoCD app created | AC-BETA-01, AC-BETA-02 |
| `promotion.feature` | Developer promotes service to staging (auto) → promotes to prod (PR review required) | AC-BETA-01, AC-BETA-04 |
| `dora-metrics.feature` | New service deployed → DORA dashboard shows its metrics within 5 min | AC-BETA-05 |

---

## 6. Cluster Readiness for Test Execution

**AKS Cluster**: `fawkes-dev-os335wqy.hcp.westeurope.azmk8s.io`

| Component | Status | Notes |
|-----------|--------|-------|
| ArgoCD | ✅ Running | 7/7 pods healthy |
| Backstage | ✅ Running | 1/1 pod healthy |
| Prometheus/Grafana | ✅ Running | Prometheus 24 restarts (investigate) |
| Tekton | ⚠️ Degraded | Application `tekton` is Degraded in ArgoCD |
| Python-fawkes-path | ✅ Running | 2/2 pods, recent PipelineRuns (some errors) |
| Java-fawkes-path | ✅ Running | 2/2 pods, recent PipelineRuns (sonar/gitops-promote errors) |
| Scaffolded services | ⚠️ Mixed | Many PipelineRun pods with errors (gitops-promote, scan-image) |
| dora-metrics | ✅ Running | Was CrashLoopBackOff 2026-11-30, now healthy |
| cert-manager | ⚠️ OutOfSync | ArgoCD shows OutOfSync, Healthy |
| datahub | ⚠️ Missing | ArgoCD shows Missing |

**Key issues to investigate before test run**:
1. Tekton Degraded — may affect pipeline execution
2. Prometheus restarts (24) — may affect metrics collection
3. Many PipelineRun errors in `fawkes` namespace (gitops-promote, sonar, scan-image)
4. cert-manager OutOfSync, datahub Missing — platform components not fully converged

---

## 7. Next Steps (Phase 1)

1. **Run existing suite** in logical chunks:
   - `make validate-e0` (no cluster needed)
   - `make validate-e1` (needs cluster)
   - `make test-e2e-argocd` (needs cluster)
   - `make test-e2e-integration` (needs cluster, longest)

2. **Capture logs** for each test run to `reports/` on this branch

3. **Triage failures** per Phase 2 process

---

## 8. Risk Assessment

| Risk | Impact | Mitigation |
|------|--------|------------|
| Tekton Degraded blocks pipeline runs | High — AC-BETA-01, 02, 05 need working pipelines | Investigate Tekton ArgoCD app health first |
| Prometheus restarts lose metrics | Medium — AC-BETA-05 evidence | Check Prometheus logs; may need restart cause fix |
| PipelineRun errors (gitops-promote) | High — end-to-end flow broken | Check Tekton pipeline definitions and gitops repo access |
| Cluster destroyed nightly | High — test state lost | Run full suite in single session; capture logs to branch |
