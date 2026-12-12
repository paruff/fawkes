# Fawkes IDP — Roadmap, Backlog & DORA Strategy

> **Purpose:** Triaged, value/effort-scored backlog and DORA metrics strategy for the
> Fawkes Internal Developer Platform. Integrates IDP core features, phased delivery, and
> the belt-level learning curriculum.
>
> **For current status, see [`EXECUTION_QUEUE.md`](../EXECUTION_QUEUE.md), not this file.**
> This file is the larger, coarser-grained triage pool `EXECUTION_QUEUE.md` promotes
> "this week's work" from; its own status columns update less frequently and can lag —
> the two disagreeing is this file's problem to fix, not `EXECUTION_QUEUE.md`'s.
>
> **Last Updated:** 2026-12-08
> **Current State:** Phase 1 (Alpha) shipped 2026-12-08
> ([#1808](https://github.com/paruff/fawkes/issues/1808),
> [verification run](https://github.com/paruff/fawkes/actions/runs/48161210740));
> Beta and Production are not built. DORA has native PromQL rules for all five keys and Alpha verifies two
> of them on `fawkes-dev-aks` (Azure). `mac-mini-k3s` deprioritized 2026-09-16
> (root-caused to one unreliable node, not k3s itself) — see
> `EXECUTION_QUEUE.md`'s header note.
> **Source of Truth for Live Status:** [#1751](https://github.com/paruff/fawkes/issues/1751)

---

## What Fawkes Is

Fawkes is a **modular GitOps Internal Developer Platform** that combines CI/CD,
observability, security, and multi-cloud provisioning. It is also a **learning
platform** (belt-level dojo) and a **DORA metrics showcase**.

The platform teaches what it implements: every feature maps to a DORA capability,
a belt level, and a concrete IDP function.

---

## IDP Core Features

| Feature | Description | Fawkes Implementation | Status |
|---------|-------------|----------------------|--------|
| **Self-Service Portal** | Central dashboard for developers to request resources | Backstage Developer Portal | 🔴 Not started |
| **Infra Provisioning** | Automated cloud resource provisioning (DBs, clusters, networks) | Terraform modules + ArgoCD | 🟡 Partial (local k3s) |
| **Deployment Management** | Automated pipelines: testing → staging → production | Tekton CI + ArgoCD GitOps | 🟡 Alpha (staging only) |
| **Service Catalog** | Searchable registry of microservices, templates, components | Backstage catalog | 🔴 Not started |
| **CI/CD Orchestration** | Integrated CI/CD tools to test and build software | Tekton (CI) + ArgoCD (CD) | 🟡 Alpha (build+scan+deploy) |
| **Observability** | Dashboards and alerts: health, logs, metrics, errors | Prometheus + Grafana + OTel + Tempo + Loki | 🟢 Live (Prometheus/Grafana/Tempo) |
| **RBAC** | Security rules: who can view, change, or deploy | ArgoCD RBAC + Sealed Secrets | 🔴 Not started |

---

## DORA Metrics Strategy

Fawkes tracks all four DORA metrics plus a fifth (Reliability) and a
platform-specific sixth (Rework Rate).

| Metric | Elite Target | Alpha (Phase 1) | Beta (Phase 2) | Production (Phase 3) |
|--------|-------------|-----------------|----------------|---------------------|
| **Deployment Frequency** | ≥ 1/day | ✅ Tracked | ✅ Tracked | ✅ Tracked |
| **Lead Time for Changes** | < 1 hour | ✅ Tracked | ✅ Tracked | ✅ Tracked |
| **Change Failure Rate** | < 5% | — | ✅ Added | ✅ Added |
| **MTTR** | < 1 hour | — | — | ✅ Added |
| **Reliability (SLO)** | 99.9% | — | — | ✅ Added |
| **Rework Rate** (Fawkes-specific) | < 10% | 🟡 Baseline TBD | 🟡 Tracked | 🟢 Tracked |

**Data pipeline:** GitHub Events → DevLake → Prometheus → Grafana dashboards

**Rework Rate thresholds:** <10% 🟢 | 10-20% 🟡 | >20% 🔴
Weekly review via `scripts/weekly-metrics.sh`

---

## Delivery Phases

> **Live status:** the status cells below are hand-maintained snapshots and can
> drift from reality (see the Phase 2 audit and `docs/elite-engineering-bridge-plan.md`
> for why). The authoritative, machine-generated source of truth is the
> [`platform-status` branch's `docs/PLATFORM_STATUS.md`](https://github.com/paruff/fawkes/blob/platform-status/docs/PLATFORM_STATUS.md),
> regenerated nightly (and on-demand) by `.github/workflows/golden-path-verification.yml`
> from the real `scripts/validate-golden-path-*.sh` results. Check there before
> trusting a 🟢 here.
>
> **Known gap (2026-09-12):** that workflow's first run shows every plane
> 🔴/⚪ — not because the platform is down, but because no
> `GOLDEN_PATH_KUBECONFIG` repo secret exists yet, so the GitHub-hosted
> runner can't reach any cluster (LAN k3s or AKS). Until that secret is
> added (see `docs/elite-engineering-bridge-plan.md` Phase 3), a 🟢 in this
> file still means "last manually verified live," not "CI-confirmed" — the
> two are not yet the same thing.

```
Phase 1 (Alpha)     Phase 2 (Beta)      Phase 3 (Production)
  Commit→Staging      Shift-Left Security   Human-in-the-Loop
  Basic Observability  Progressive Delivery  5-Key DORA
  2-Key DORA           Self-Service Portal   SLO-Based Rollback
        │                     │                     │
        ▼                     ▼                     ▼
  #1804 / #1808         #1805                 #1806
```

### Phase 1 — Alpha: Commit-to-Staging (#1804, #1808)

**Goal:** Push to `main` → CI builds → scans → signs → pushes image → GitOps PR → ArgoCD syncs to staging → basic observability visible.

| IDP Feature | Deliverable | Status |
|-------------|-------------|--------|
| CI/CD Orchestration | Build → scan → sign → SBOM → GHCR push | ✅ Live |
| Deployment Management | GitOps PR + auto-merge → ArgoCD sync | ✅ Live |
| Observability | OTel collector + Prometheus + Grafana | ✅ Live |
| DORA (2-key) | Deployment Frequency + Lead Time in Grafana | 🟢 **Done 2026-12-08**: per-service values for `python-fawkes-path` on `fawkes-dev-aks`; dora plane of [golden-path-verification run 48161210740](https://github.com/paruff/fawkes/actions/runs/48161210740) |

**Status 2026-12-08: shipped.** Closed on a green
[golden-path-verification run](https://github.com/paruff/fawkes/actions/runs/48161210740)
(8 planes, 52 checks); the #1804 criteria check is on
[#1808](https://github.com/paruff/fawkes/issues/1808#issuecomment-7530791365).
Of the tasks below, #1569 (remote Terraform state) is Production scope and #1578 (an
AWS IRSA role) is not on the AKS Alpha path; both stay open outside Alpha.

**Remaining tasks (audited 2026-09-12 against actual GitHub issue state; see the status line above):**
- #1572 — Confirm DORA metrics queryable in Grafana (P0)
- #1569 — Terraform remote state backend (P0)
- #1855 — DevLake GitHub GraphQL collector fix (P0)
- #1797 — Replace CHANGE_ME_* with Sealed Secrets
- #1578 — Wire IRSA role ARN into python-fawkes-path
- #1581 — Verify CI quality gates are green
- ~~#1959 — ArgoCD stability (P0 — crash-looping under load)~~ ✅ Closed — `chore(argocd): throttle repo-server/controller concurrency to stop crash-looping under load`
- ~~#1693 — rag-service Dockerfile fix~~ ✅ Closed via PR #1998
- ~~#1936 — BDD step definitions for quality gates~~ ✅ Closed
- ~~#1842 — ApplicationSet for platform-applications~~ ✅ Done — confirmed live 2026-09-12: both `platform-applications` and `path-based-applications` ApplicationSets are the real, active owners of every current Application (verified via `ownerReferences` on the live cluster)

### Phase 2 — Beta: Shift-Left Security (#1805)

**Goal:** Failing quality gates block promotion. At least one service deploys via canary/blue-green with automated rollback. Chaos experiments on staging. Change Failure Rate visible.

**Status as of 2026-09-17:** DORA is now done (exceeded — all 5 keys live, not just 3), reached via a completely different path than this table originally scoped (native Prometheus recording rules replacing DevLake, decommissioned 2026-09-16 — see `docs/adr/ADR-038 native-promql-dora-metrics.md`). What's marked 🟡 below is real, running infrastructure that hasn't yet had its specific end-to-end behavior (a blocked bad deploy, an exercised rollback) live-observed — unchanged since 2026-09-12, now on `fawkes-dev-aks` (Azure) rather than `mac-mini-k3s`.

| IDP Feature | Deliverable | Status |
|-------------|-------------|--------|
| CI/CD Orchestration | Quality gates block bad deploys | 🟢 **Done 2026-09-17**: live-verified on `fawkes-dev-aks`. A real bad commit failed SonarCloud's gate and stopped the pipeline before `gitops-promote`; a clean commit passed and proceeded. Also found and fixed a real bug: `sonar-scan` failed on every run (not just bad ones) due to a PVC-permission/UID mismatch. See `docs/phase-2-closure-plan.md` Phase 1. |
| Deployment Management | Argo Rollouts canary/blue-green | 🟢 **Done 2026-09-17**: live-verified on `fawkes-dev-aks`. Two forced Rollout revisions both paused at 50% canary weight and were automatically aborted/rolled back by the `AnalysisTemplate` with zero manual intervention. See `docs/DEPLOYMENT_STRATEGY.md` Canary deployments row. |
| Observability | Alertmanager + crash-loop notifications | 🟢 Live since Phase 1 (`KubernetesPodCrashLooping` → `platform-team` Slack receiver). **Corrected 2026-09-17:** the DevLake-CFR-correlation receiver this row previously described (#2042) is moot — DevLake is decommissioned. Alertmanager now feeds MTTR directly via a real `ArgoCDAppDegraded` alert reaching Prometheus's `ALERTS_FOR_STATE` (`dora:fdrt_hours:p50_30d`), confirmed live against a genuine incident. CFR comes from ArgoCD sync-failure ratio instead, not Alertmanager — see the DORA row below. |
| Security | Shift-left SAST/DAST in pipeline | 🟡 SAST (SonarCloud gate) **live-verified 2026-09-17** via the row above. DAST (`dast-baseline-scan` OWASP ZAP task, #2048) is merged but standalone — not yet wired into a pipeline trigger path or run against a live target |
| DORA (5-key) | All 5 DORA metrics | 🟢 **Corrected 2026-09-17** (was 🔴, blocked on dead DevLake dependency — #1919/#2079's DevLake-webhook framing never happened and never will). All 5 keys live via native PromQL on `fawkes-dev-aks`: Deployment Frequency, Lead Time, Change Failure Rate (`dora:change_failure_rate:ratio30d`, from ArgoCD sync failures — no dashboard panel wired to it yet, see #1946), real Alertmanager-backed MTTR, and Rework Rate (resolved definition + GitHub-derived implementation, `scripts/weekly-metrics.sh`). This exceeds the epic's original "3-key" scope. |

**Key issues:** #1925 (verified, no fix needed), #1934 (#2033), #1937 (#2035), #1938 (python-fawkes-path#3), #1939 (#2037), #1940/#1941 (#2038), #1942 (blocked on live canary), #1944 (#2040), #1945 (#2042), #1946 (CFR data exists now, just needs a panel — no longer blocked on DevLake), #1947 (#2044)

**Remaining to fully close Phase 2:**
- ~~Live-verify the quality gate actually blocks a bad deploy~~ ✅ Done 2026-09-17
- ~~Trigger a real canary rollout on python-fawkes-path and observe an automated rollback~~ ✅ Done 2026-09-17
- #1942 — wire chaos experiments into the canary traffic-shift step (both dependencies above now done — see `docs/DEPLOYMENT_STRATEGY.md`'s newly-found `ServiceMonitor` gap first, since the canary's success path with real passing metrics isn't demonstrated yet)
- #1946 — add a Grafana panel for the already-live `dora:change_failure_rate:ratio30d` series (small, unblocked)
- DevEx (basic): Backstage deployed, golden-path components registered in its live catalog — 🔴 not started, required for Beta per `MILESTONES.md` H2's 2026-09-16 addendum

### Phase 3 — Production: Human-in-the-Loop (#1806)

**Goal:** Production deployment requires human approval through portal. Traffic split between versions. All 5 DORA metrics visible. Error-budget breach triggers automated rollback.

| IDP Feature | Deliverable | Status |
|-------------|-------------|--------|
| Self-Service Portal | Backstage with pipeline status, TechDocs | 🔴 Not started |
| Service Catalog | Backstage catalog for all services | 🔴 Not started |
| RBAC | Portal-gated production promotion | 🔴 Not started |
| Deployment Management | Production traffic routing | 🔴 Not started |
| DORA (5-key) | All metrics in one dashboard | 🔴 Not started |

**Key issues:** #1805, #1806, Backstage portal work

---

## Education Principles (Belt Levels)

Fawkes teaches platform engineering through a belt-level curriculum:

| Belt | Focus | DORA Capability |
|------|-------|-----------------|
| **White** | Basic CI/CD, Git fundamentals | Deployment Frequency |
| **Yellow** | Observability basics, structured logging | Lead Time for Changes |
| **Orange** | Security scanning, secrets management | Change Failure Rate |
| **Green** | Progressive delivery, chaos engineering | MTTR |
| **Blue** | Self-service portals, developer experience | Reliability |
| **Black** | Full platform ownership, DORA optimization | All 5 metrics |

Each belt maps to concrete issues and verification planes. See
`docs/golden-path-verification-planes.md` for the 7 verification planes:
Pipeline, GitOps, Observability, DORA, Security, Resources, DevEx.

---

## Open Issues by Phase

### Phase 1 — Alpha (Critical Path)

> Audited 2026-09-12 against live GitHub issue state (Phase 2 backlog-audit
> pass, `docs/elite-engineering-bridge-plan.md` Phase 2). Closed since last
> update, removed from this table: #1959, #1693, #1842, #1573 (all ✅ closed).

| # | Title | Priority | Agent? |
|---|-------|----------|--------|
| #1855 | DevLake GitHub GraphQL collector failing | P0 | infra (cluster) |
| #1569 | Terraform remote state backend | P0 | infra (credentials) |
| #1572 | Confirm DORA metrics queryable in Grafana | P0 | infra (cluster) |
| #1797 | Replace CHANGE_ME_* with Sealed Secrets | P1 | mimo ✅ |
| #1578 | Wire IRSA role ARN into python-fawkes-path | P1 | mimo ✅ |
| #1581 | Verify CI quality gates are green | P1 | mimo ✅ |

### Phase 1 — Alpha (Important)

> Closed since last update, removed from this table: #1936, #1947, #1944,
> #1945 (all ✅ closed).

| # | Title | Priority | Agent? |
|---|-------|----------|--------|
| #1946 | Add CFR panel to DORA Grafana dashboard | P1 | mimo ✅ |
| #1796 | BDD step-definition gap for 42 feature files | P1 | mimo ✅ |
| #1792 | Extend build→scan→sign→SBOM→GitOps to 14 services | P1 | mimo ✅ |

### Phase 1 — Alpha (Nice to Have)

> Closed since last update, removed from this table: #1495 (✅ closed).

| # | Title | Priority | Agent? |
|---|-------|----------|--------|
| #1948 | Document CFR methodology in docs/METRICS.md | P2 | mimo ✅ |
| #1943 | Write chaos-testing runbook | P2 | mimo ✅ |
| #1496 | Weekly CI job for pip determinism | P2 | mimo ✅ |
| #1950 | Add scripts/validate-golden-path-devportal.sh | P2 | mimo ✅ |
| #1949 | Add pipeline-status card for Backstage | P2 | mimo ✅ |

### Phase 2 — Beta

> Closed since last update, removed from this table: #1925, #1934, #1937,
> #1939, #1940, #1941 (all ✅ closed) — matches the "code/GitOps merged"
> status already noted in the Phase 2 table above.

| # | Title | Priority | Agent? |
|---|-------|----------|--------|
| #1938 | Add python-fawkes-path integration test suite | P1 | mimo ✅ |
| #1942 | Wire chaos experiments into canary traffic-shift | P2 | mimo ✅ |

### Phase 2/3 — Cross-cutting

| # | Title | Priority | Agent? |
|---|-------|----------|--------|
| #1715 | Upgrade design-system toolchain (storybook 7→10, vite 5→8) | P2 | mimo ✅ |
| #1735 | Upgrade kube-prometheus-stack 66→89 | P2 | infra |
| #1737 | Upgrade OpenSearch 2→3.8 (deferred: replaced by Loki, ADR-035; only needed if DataHub is un-parked) | P3 | infra |
| #1680 | Consolidate to one DORA implementation | P2 | infra |
| #1856 | Tekton: set up tunnel for GitHub webhook | P1 | infra |
| #1858 | Tekton: exercise gitops-promote end-to-end | P1 | infra |
| #1661 | Tekton: validate Phase 1 deployment | P2 | mimo ✅ |
| #1922 | Move k8s dev off MacBook to multi-node pool | P2 | human |

### Not Phase-Scoped (Infrastructure / Ops)

| # | Title | Priority |
|---|-------|----------|
| #684 | Audit and purge secrets from Git history | P1 (human) |
| #1153 | Terraform remote state backend (Azure Blob) | P0 |
| #1156 | Wire gen_ai.* OTEL spans to Prometheus | P2 |

---

## Scoring System

| Field | Values | Meaning |
|-------|--------|---------|
| **V** (Value) | 1–5 | 5 = Phase blocker; 4 = high value; 3 = medium; 2 = nice-to-have; 1 = minimal |
| **E** (Effort) | XS / S / M / L / XL | XS < 2h; S = 2–4h; M = 4–8h; L = 1–2d; XL > 2d |
| **Score** | integer | `(V × 2) − effort_pts` where XS=1, S=2, M=3, L=4, XL=5. Higher = do first. |
| **Agent Ready** | Y / P / N | Y = fully specced; P = run `issue-writer` first; N = human-only |

---

## Agent Assignment Map

| Agent | Specialty | Example Issues |
|-------|-----------|----------------|
| `mimo` (opencode) | Python, YAML, docs, config edits, test writing | #1693, #1797, #1578, #1936, #1947 |
| `infra-gitops` | Terraform, Helm, ArgoCD, K8s manifests | #1153, #1842, #1939 |
| `test-engineer` | pytest, pytest-bdd Gherkin, BATS, acceptance tests | #1581, #1936, #1947 |
| `docs-writer` | README, ADRs, runbooks, API docs | #1573, #1948, #1943 |
| **Human only** | Git history rewrite, cluster debugging, architecture decisions | #684, #1959, #1855 |

---

## Known Limitations

| ID | Description | Impact | Tracking |
|----|-------------|--------|----------|
| KL-01 | No Terraform remote backend | State corruption risk | #1153 |
| KL-02 | Weaviate required for RAG (no local fallback) | RAG service can't run locally | — |
| KL-03 | Focalboard integration degraded | DORA CFR incomplete | Post-MVP |
| KL-04 | Azure module duplication | Maintenance burden | — |
| KL-06 | DevLake ArgoCD plugin manual config | DORA breaks after reinstall | — |
| KL-10 | SonarCloud default branch mismatch | Quality gate can't wait | #1934 |

See `docs/KNOWN_LIMITATIONS.md` for full details.

---

## How to Use This Document

1. **Pick the top-scored issue from the current phase** that is `Agent Ready = Y`.
2. **Check cluster state** — P0 issues require cluster access; P1/P2 may be mimo-compatible.
3. **For `Agent Ready = P` issues**, run `issue-writer` first to expand the issue body.
4. **After completion**, update issue status and move to the next.
5. **Update this document** after each phase completes.

---

_Maintained by `@docs-agent`. Update after each sprint or triage session._
_Score formula: `(V × 2) − effort_points` where effort_points: XS=1, S=2, M=3, L=4, XL=5_
