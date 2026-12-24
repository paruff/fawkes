# PRD: Fawkes — Composable Internal Developer Platform (Active PRD v0.2)

**Traces to:** uFawkes.dev [suite intent](https://github.com/uFawkes/uFawkes.dev/blob/main/docs/ai-sdlc/suite-release/intent.md) → [suite release plan](https://github.com/uFawkes/uFawkes.dev/blob/main/docs/ai-sdlc/suite-release/plan.md)
**Status:** Active — single source of truth for the 30-day cycle. Updated 2026-12-24
**Owner:** @paruff | **Repo:** uFawkes/fawkes | **Horizon:** Rolling 30 days

> **Suite goals:** [suite intent](https://github.com/uFawkes/uFawkes.dev/blob/main/docs/ai-sdlc/suite-release/intent.md) (7 products + 3 golden paths)
> **Current milestone:** [0.5 Self-serve delivery](https://github.com/uFawkes/fawkes/milestone/17). 0.4 shipped as [`v0.4.0`](https://github.com/uFawkes/fawkes/releases/tag/v0.4.0) on 2026-12-23. Milestones are named for the value they deliver, not Alpha/Beta: [release roadmap](../ai-sdlc/release-roadmap/plan.md)
> **Board:** [the suite board](https://github.com/orgs/uFawkes/projects/1) (uFawkes org Project 1) holds status; each open issue belongs in a [GitHub milestone](https://github.com/uFawkes/fawkes/milestones) with the roadmap's name for it

1. Problem

Fawkes solves the problem of platform engineering being assembled ad hoc — teams (and solo developers) stitch together GitOps, CI/CD, observability, secrets, and learning materials by hand, and the result drifts. The product's own pain points mirror this:

· Plans and docs drift from execution. The suite board (org Project 1) and the written plans are out of sync, which means the board cannot be trusted as a signal for what to do next.
· The loop closes too late. Learning happens at the end of a session, if at all, rather than feeding the next planning step.
· Improvement is implied, not measured. DORA is the stated goal, but the connection between a day's work and lead time / change-failure rate is not yet explicit.

Adopting organizations have a second problem: they already run Git hosts, CI, planning and observability tools, and a platform that asks them to replace those tools stalls. The adoption bet (2026-12-16) is that Fawkes becomes the front door to the tools a team already has, through a Backstage control plane and standard APIs, and measures delivery whichever tools do the work.

Direction (owner, 2026-12-24): Fawkes is the whole platform, moving toward an AI software factory: work goes in as an issue, an agent makes the change, the platform's own gates check it, a person approves it, and it ships through the same golden path as any other change. The suite (uFawkes.dev and its stacks) is for learning and has its own goals. Today a person still starts and checks each agent's work here, so this is a direction, not something Fawkes does yet.

The product opportunity is to make Fawkes self-improving: the platform should run on its own golden paths and be measured by the same DORA metrics it gives its users.

2. Goals and non-goals

Goals (next 30 days):

1. Single source of truth for scope: GitHub milestones and the suite board (org Project 1) own what is in scope and its status; this PRD states why (problem, users, success metrics). The issue list is not copied here (release roadmap decision R6).
2. DORA visibility: every deployment produces a measurable event for DORA's five software delivery metrics (change lead time, deployment frequency, failed deployment recovery time, change fail rate, deployment rework rate), using the existing dora-instrumentor skill to instrument GitHub Actions and capture ArgoCD sync completion.
3. (Withdrawn 2026-12-22.) The per-session learning log never started; session notes live in the agents' memory and in issue comments.
4. Contributor-grade onboarding: the "Path 0 → Path A → Path B" progression stays intact, with no regression in clone-to-running time.
5. Milestone 0.4, Golden paths you can trust (AC-BETA-02, 04, 06), shipped on 2026-12-23. 0.5, Self-serve delivery (AC-BETA-01, 05), is current; keep it moving. 0.6 and 0.8 wait until someone outside the project asks for them: [release roadmap](../ai-sdlc/release-roadmap/plan.md).
6. Continuous improvement: skills, agents and commands carry frontmatter that sets their boundaries, and `REVIEW.md` follows the layered review model. Every repeated review comment moves into a skill, lint rule or doc.
7. First test of the factory direction: a trial of ten small changes on the Python golden path, to staging only, before any factory spec is written: [software factory plan](../ai-sdlc/software-factory/plan.md).

Non-goals (explicitly out of scope for this cycle):

· Teaching platform engineering step by step. That is the suite's job, through uFawkesDojo; Fawkes links to it.
· A factory that ships to production without a person approving the change.
· Professional support / SLA offering (roadmap item, not yet available).
· Replacing the composable uFawkes stack model with a monolith.
· Multi-cloud parity beyond the existing AWS/Azure/GCP Terraform/Crossplane paths.

3. Users

User Primary need Evidence of success
Solo platform engineer (owner) Trust the board, see DORA move, hand small changes to agents without losing control Board and PRD agree; lead-time trend visible
Evaluator (Path A) Clone → running platform in ~20 min with 5 core components make dev-up succeeds; make dev-status prints URLs
Adopting team (Path B/C) Full core platform on AKS first, from tagged releases Empty subscription to working platform through CI-gated apply (0.6)
Adopting team that keeps its tools A heads-up display over their existing Git host, CI, planning and observability tools Every service on one Backstage page with live status and DORA (0.7 to 1.0)

These are intended users. As of 2026-12-24 only the owner row is backed by real use: no interview notes or outside adopter are on file. Someone learning with one stack and no Kubernetes (Path 0) is the suite's user, not this PRD's.

4. Product scope

4.1 Core platform (must remain intact)

ArgoCD GitOps reconciliation, Backstage portal, Tekton CI/CD, Prometheus/Grafana DORA dashboards (PromQL rules, ADR-038), OpenBao secrets through External Secrets (ADR-037), and the sample application that demonstrates CI/CD + DORA. The platform is Kubernetes-orchestrated, multi-cloud ready, with Terraform/Crossplane for IaC.

4.2 Composable stacks (separate repos, integrated via golden paths)

· uFawkesObs — Prometheus, Grafana, Loki; Brown Belt observability labs.
· uFawkesPipe — CI/CD pipelines, Buildpacks, DevSecOps; Yellow Belt CI/CD labs.
· uFawkesDevX — developer experience + golden-path templates; Green Belt GitOps labs.
· uFawkesSec — security plane (DefectDojo, Infisical, Trivy, Falco) with policy-as-code.

The golden-path validation skill enforces required structure: pipeline-spec.yaml, .github/workflows/ci.yml, .github/workflows/cd.yml, overlays/.

5. Functional requirements (session-level)

FR-1 — (Withdrawn 2026-12-22.) The PRD-to-board sync was never built; scope lives in GitHub milestones and on the suite board (org Project 1).

FR-2 — (Withdrawn 2026-12-22.) The "Today's outcome" section only ever held template text.

FR-3 — Execution guardrails.
Agent scope is fenced to specific files/modules for the session. Pre-commit and pre-push hooks remain the first verification layer (lint, fast tests, secret detection).

FR-4 — Independent verification (generator ≠ verifier).
At least one non-trivial change per session is verified by a fresh-context reviewer that does not see the implementation rationale. The verifier's disagreement with the author's own read is logged as a high-value signal.

FR-5 — DORA event emission.
Every production deployment emits: lead_time_start (earliest commit), deploy_timestamp (ArgoCD sync complete), change_failure boolean, recovery start/stop for a failed deployment, and a rework boolean (an unplanned deployment made because of a production incident). Lead time is computed as deploy_timestamp − first_commit_timestamp. Until this is built, the dashboards show stand-ins (Tekton run time for lead time, extra Argo CD syncs for rework) and must say so.

FR-6 — (Withdrawn 2026-12-22.) The learning log never started; see goal 3.

6. Success metrics (DORA-first)

Names and meanings follow DORA's current five metrics (dora.dev, read 2026-12-24). They show whether delivery is improving; a performance band is not a target.

Metric Definition in Fawkes Baseline (to capture in week 1) 30-day target
Change lead time First commit → ArgoCD sync complete in production Not yet measured (the dashboard shows pipeline run time) Instrumented and trending
Deployment frequency Production deployments per day Not yet measured (the dashboard counts every ArgoCD sync, all environments) Stable or increasing
Change fail rate Production deployments requiring immediate intervention, such as a rollback or hotfix ÷ total production deployments Not yet measured Baseline + one improvement
Failed deployment recovery time Failed production deployment → service restored Not yet measured Baseline + one improvement
Deployment rework rate Unplanned production deployments made because of an incident ÷ total production deployments Not yet measured Baseline

Supporting metric: clone-to-running time on Path A stays ≤ 20 minutes.

7. Dependencies and constraints

· GitHub Actions + ArgoCD: the DORA instrumentor requires ArgoCD sync events to be reachable from Actions (webhook or API). If not reachable, that integration is the first technical dependency.
· Single-operator constraint: every gate must be executable in minutes, not hours. No gate may require a second human.
· No compliance/audit constraints currently, so automation can be aggressive — but the generator≠verifier principle is still enforced by process, not by tooling alone.
· Composability constraint: changes to the core platform must not break the Path 0 Docker-stack experience or the golden-path validation contract.

8. Risks and mitigations

Risk Mitigation
DORA instrumentation captures merge time instead of deploy time Anchor lead time to ArgoCD sync completion, not GitHub merge.
Solo-dev verification collapses into self-review Fresh-context verifier is mandatory for one change/session; log disagreements.

9. Open questions

1. (Resolved 2026-12-22.) The active PRD is this file, `docs/prd/active.md`.
2. Are ArgoCD sync events already reachable from GitHub Actions, or is that the missing link for FR-5?
3. (Resolved 2026-12-24.) The Dojo is not a product surface of this PRD. It belongs to the suite, whose intent carries its learning goals.

---

## Open Questions (Resolve to Close Cycle)

1. **ArgoCD sync events from GitHub Actions?** — Needed for FR-5 DORA emission. If not reachable, that's the first technical dependency.
2. **What a factory change must cost and return to be worth it?** — The ten-change trial (goal 7) gives the first numbers; write the factory spec after it, not before.

*Resolve these to tighten FR-5 into exact acceptance criteria.*
