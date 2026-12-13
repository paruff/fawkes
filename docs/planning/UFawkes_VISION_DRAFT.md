# uFawkes Suite — Vision

> **Horizon:** Years | **Owner:** @paruff | **Review cadence:** Annually, or when a core principle is challenged by real usage
> **Scope:** All 7 product repos + 3 golden-path repos

---

## North Star

A composable Internal Developer Platform that gives delivery teams **DORA metrics** and a **built-in dojo**, so that platform engineers can both *run* elite-performing delivery infrastructure and *learn* how it works — not choose one or the other.

The suite is **7 products + 3 golden paths**, versioned and released independently but governed by shared principles and a common release cadence.

---

## The Suite (10 Repos)

| Product Repos (7) | Golden-Path Repos (3) |
|---|---|
| **uFawkes.dev** — Suite coordination, docs, status, release automation | **python-fawkes-path** — Python reference service |
| **uFawkesAI** — Agent tooling, CDE, skills, SDLC engine | **python-fawkes-path-gitops** — Its GitOps repo |
| **uFawkesObs** — Prometheus, Grafana, Loki, OTel; DORA metrics | **java-fawkes-path** — Java reference service |
| **uFawkesPipe** — Tekton CI/CD, Buildpacks, DevSecOps | *(more added per language)* |
| **uFawkesDevX** — Backstage, templates, golden-path validation | |
| **uFawkesDojo** — Belt curriculum, labs, progression | |
| **fawkes** — The integrated platform (ArgoCD, Tekton, OpenBao, DORA) | |

**Each repo is independently versioned, released, and usable alone.** The suite plan coordinates cross-repo gates; repo plans handle internal work.

---

## Core Principles (Non-Negotiable)

These apply to **every repo in the suite**. They are the filter every milestone, plan, and PR gets checked against.

1. **Developer experience is paramount.** Every feature must improve productivity, reduce cognitive load, or enable self-service — for the platform engineer/DevOps persona specifically.
2. **Measure everything.** If it can't be measured, it can't be improved — DORA + SPACE instrumentation is load-bearing, not an add-on.
3. **Security is non-negotiable.** Scanning, policy enforcement, and compliance are built in, not bolted on after.
4. **Learn while building.** The platform doubles as a learning environment (the Dojo) with an integrated belt-level curriculum — this is the suite's actual product differentiator.
5. **Community over features.** A healthy, engaged community is worth more long-term than a feature-complete platform nobody understands.
6. **Open by default.** Decisions, roadmap, metrics, and discussions are public unless privacy requires otherwise.
7. **Opinionated but extensible.** Golden paths cover 80% of use cases; the other 20% can customize rather than fork.
8. **Multi-cloud from day one.** Design for cloud portability even where the current implementation (AWS/Azure) is ahead of GCP.
9. **Tekton-first CI/CD.** All CI/CD pipelines use Tekton TaskRuns/Pipelines running in-cluster. Jenkins is retired everywhere.

---

## Phase Gates (H1/H2/H3)

The suite advances through **three phases**, each with a release gate. Releases are gate-driven, not date-driven.

### H1 — Alpha (Current: fawkes Alpha, Obs 1.0, Pipe 2.0, DevX stable, AI 2.0, Dojo 0.2)

**Goal:** One service commit → staging in one clean run; 2 DORA keys queryable; no P0 security issues.

| Required Planes | Verification |
|---|---|
| Pipeline (Tekton build→scan→sign→SBOM) | Live run on AKS/k3d |
| GitOps (ArgoCD sync from PR) | Live sync |
| Observability (OTel → Prometheus → Grafana) | Live dashboards |
| DORA (Deployment Frequency, Lead Time) | Native PromQL, real data |

**Non-goals for Alpha:** Self-service portal, RBAC/production gating, 5-key DORA, GCP, enterprise support.

### H2 — Beta (Next: fawkes Beta, client-scale delivery)

**Goal:** Non-maintainer scaffolds → production via reviewed promotion; 4 DORA keys; SSO; infrastructure from tagged releases.

| Required Planes (adds to H1) | Verification |
|---|---|
| Security (quality gates block bad deploys) | Real bad commit stopped |
| Progressive Delivery (canary + automated rollback) | Live forced rollback |
| DevEx (Backstage catalog + scaffolding) | Non-maintainer succeeds |
| DORA (+ CFR = 3-key; **exceeded: all 5 keys live**) | Grafana panels from native rules |

**Non-goals for Beta:** Production traffic routing, deep DevEx (RBAC-gated approval), chaos engineering (canary only).

### H3 — Production (Future)

**Goal:** Production traffic routing; RBAC-gated promotion; error-budget-triggered rollback; all 5 DORA keys unified.

| Required Planes (adds to H2) | Verification |
|---|---|
| DevEx (self-service portal, RBAC) | Adopter team onboarded |
| Progressive Delivery (production traffic split) | Live production deploy |
| Security (secrets enforcement, policy-as-code, network) | Audit pass |
| Resources (production-grade limits, PVCs, DB health) | Load test + SLO |

---

## Cross-Repo Invariants

These hold across **all 10 repos**:

| Invariant | Enforcement |
|---|---|
| `intent.md` → `spec.md` → `plan.md` artifact chain | CI check (`check-artifact-chain.sh`) |
| Conventional Commits on every commit | `ci-commit-lint.yml` (required) |
| PR ≤ 400 lines | CI blocks; override = `large-pr-approved` label |
| No secrets in git | `gitleaks` + pre-commit; `CHANGE_ME_*` = fail |
| `goal:` issues on Project #7 for releases | Suite plan sync rules |
| Routing labels = WHO, not state | `goal`, `claude-code`, `opencode,model:*` |
| Status lives ONLY on Project #7 | No status labels, no ✅ in plans |

---

## Non-Goals (Permanent, Suite-Wide)

We will **never** build:
- A source-control replacement
- A project-management tool
- An application framework
- A hosted SaaS version of the platform (open source only)

---

## The Riskiest Assumption

**That platform engineers will choose a platform that requires understanding how it works over one that abstracts that complexity away entirely.**

Every competing IDP (Backstage-as-a-service, Port, Humanitec) races toward "invisible platform." uFawkes bets the opposite: pairing the platform with a belt-level dojo curriculum is a *feature*, not overhead. If the market wants invisible, not teachable — the dojo investment is dead weight.

---

## How This Connects

| Tier | Document | Purpose |
|---|---|---|
| **Years** | **This file (uFawkes.dev/VISION.md)** | Suite north star, principles, phase gates |
| **Months** | **uFawkes.dev/docs/ai-sdlc/suite-release/plan.md** | Phase 0–6 cross-repo release plan |
| **Weeks** | **Each repo's `docs/prd/active.md`** | 30-day rolling PRD, traces to suite phase |
| **Feature** | **Each repo's `docs/ai-sdlc/<feature>/`** | intent→spec→plan, traces to repo PRD |
| **Today** | **Project #7 (GitHub Projects)** | Status, routing, execution surface |
| **Reality** | **`platform-status` branch / `PLATFORM_STATUS.md`** | Machine-generated live verification |

---

## Repository-Specific Scope

Each repo's `docs/prd/active.md` **must** open with:

```markdown
**Traces to:** uFawkes.dev/VISION.md → suite-release plan Phase <N> (<Release Name>)
```

Then define its 30-day goals that roll up to the suite phase gate.

---

## Change Log

| Date | Change | Author |
|---|---|---|
| 2026-12-05 | Draft created from fawkes/VISION.md + MILESTONES.md | @paruff |

---

*This is the suite-level vision. Repo-level PRDs trace here. When in doubt, the suite principles win.*
