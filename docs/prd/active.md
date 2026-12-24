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

The product opportunity is to make Fawkes self-improving: the platform should demonstrate the same DORA-driven, learning-in-the-loop behavior it teaches through the Dojo.

2. Goals and non-goals

Goals (next 30 days):

1. Single source of truth for scope: GitHub milestones and the suite board (org Project 1) own what is in scope and its status; this PRD states why (problem, users, success metrics). The issue list is not copied here (release roadmap decision R6).
2. DORA visibility: every deployment produces a measurable event for lead time, change-failure rate, and MTTR, using the existing dora-instrumentor skill to instrument GitHub Actions and capture ArgoCD sync completion.
3. (Withdrawn 2026-12-22.) The per-session learning log never started; session notes live in the agents' memory and in issue comments.
4. Contributor-grade onboarding: the "Path 0 → Path A → Path B" progression stays intact, with no regression in clone-to-running time.
5. Milestone 0.4, Golden paths you can trust (AC-BETA-02, 04, 06), shipped on 2026-12-23. 0.5, Self-serve delivery (AC-BETA-01, 05), is current; keep it moving. 0.6 and 0.8 wait until someone outside the project asks for them: [release roadmap](../ai-sdlc/release-roadmap/plan.md).
6. Continuous improvement: skills, agents and commands carry frontmatter that sets their boundaries, and `REVIEW.md` follows the layered review model. Every repeated review comment moves into a skill, lint rule or doc.

Non-goals (explicitly out of scope for this cycle):

· Professional support / SLA offering (roadmap item, not yet available).
· Replacing the composable uFawkes stack model with a monolith.
· Multi-cloud parity beyond the existing AWS/Azure/GCP Terraform/Crossplane paths.

3. Users

User Primary need Evidence of success
Solo platform engineer (owner) Trust the board, see DORA move, learn without a separate retro ritual Board and PRD agree; lead-time trend visible
Evaluator (Path A) Clone → running platform in ~20 min with 5 core components make dev-up succeeds; make dev-status prints URLs
Dojo learner (Path 0) One stack + one belt, no Kubernetes required Docker Compose stack runs in ~10 min; Dojo lab passes
Adopting team (Path B/C) Full core platform on AKS first, from tagged releases Empty subscription to working platform through CI-gated apply (0.6)
Adopting team that keeps its tools A heads-up display over their existing Git host, CI, planning and observability tools Every service on one Backstage page with live status and DORA (0.7 to 1.0)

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
Every production deployment emits: lead_time_start (earliest commit), deploy_timestamp (ArgoCD sync complete), change_failure boolean, and MTTR start/stop. Lead time is computed as deploy_timestamp − first_commit_timestamp.

FR-6 — (Withdrawn 2026-12-22.) The learning log never started; see goal 3.

6. Success metrics (DORA-first)

Metric Definition in Fawkes Baseline (to capture in week 1) 30-day target
Lead time for changes First commit → ArgoCD sync complete Not yet measured Instrumented and trending
Deployment frequency ArgoCD sync events per day Multiple/day (GitOps-style) Stable or increasing
Change-failure rate Deployments requiring rollback or hotfix ÷ total deployments Not yet measured Baseline + one improvement
MTTR Incident open → service restored Not yet measured Baseline + one improvement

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
3. Should the Dojo curriculum be treated as a product surface in this PRD (with its own success metric), or as supporting documentation for now?

---

## Open Questions (Resolve to Close Cycle)

1. **ArgoCD sync events from GitHub Actions?** — Needed for FR-5 DORA emission. If not reachable, that's the first technical dependency.
2. **Dojo as product surface?** — If yes, add Dojo success metric to §6. If no, keep as supporting documentation.

*Resolve these to tighten FR-5 into exact acceptance criteria.*
