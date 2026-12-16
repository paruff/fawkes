# PRD: Fawkes — Composable Internal Developer Platform (Active PRD v0.2)

**Traces to:** uFawkes.dev/VISION.md → suite-release plan Phase 7
**Status:** Active — single source of truth for the 30-day cycle. Updated 2026-12-16
**Owner:** @paruff | **Repo:** paruff/fawkes | **Horizon:** Rolling 30 days

> **Suite vision:** uFawkes.dev/VISION.md (7 products + 3 golden paths)
> **Current milestone:** 0.4 Golden paths you can trust. Milestones are named for the value they deliver, not Alpha/Beta: [release roadmap](../ai-sdlc/release-roadmap/plan.md)
> **Board:** Project #7 (rendered view of this PRD — never edit by hand); every open issue sits in a GitHub milestone of the same name

1. Problem

Fawkes solves the problem of platform engineering being assembled ad hoc — teams (and solo developers) stitch together GitOps, CI/CD, observability, secrets, and learning materials by hand, and the result drifts. The product's own pain points mirror this:

· Plans and docs drift from execution. The GitHub Project 7 board and the written plans are out of sync, which means the board cannot be trusted as a signal for what to do next.
· The loop closes too late. Learning happens at the end of a session, if at all, rather than feeding the next planning step.
· Improvement is implied, not measured. DORA is the stated goal, but the connection between a day's work and lead time / change-failure rate is not yet explicit.

Adopting organizations have a second problem: they already run Git hosts, CI, planning and observability tools, and a platform that asks them to replace those tools stalls. The adoption bet (2026-12-16) is that Fawkes becomes the front door to the tools a team already has, through a Backstage control plane and standard APIs, and measures delivery whichever tools do the work.

The product opportunity is to make Fawkes self-improving: the platform should demonstrate the same DORA-driven, learning-in-the-loop behavior it teaches through the Dojo.

2. Goals and non-goals

Goals (next 30 days):

1. Single source of truth: the active PRD lives in the repo as markdown, and the GitHub Project board is a rendered view of it — not a parallel tracker.
2. DORA visibility: every deployment produces a measurable event for lead time, change-failure rate, and MTTR, using the existing dora-instrumentor skill to instrument GitHub Actions and capture ArgoCD sync completion.
3. Closed learning loop: each session ends with one logged observation per gate (plan, execute, verify), and the next session's plan must cite or act on one prior observation.
4. Contributor-grade onboarding: the "Path 0 → Path A → Path B" progression stays intact, with no regression in clone-to-running time.
5. Ship milestone 0.4, Golden paths you can trust (AC-BETA-02, 04, 06), and keep 0.5 and 0.6 moving: [release roadmap](../ai-sdlc/release-roadmap/plan.md). No milestone waits on adopter engagement.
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
Adopting team that comes as it is One heads-up display over their existing Git host, CI, planning, observability and cloud tools; Fawkes fills the gaps Every service on one Backstage page with its value stream, live status and DORA (0.7 to 1.0)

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

FR-1 — Active PRD → board sync (PDLC → SDLC seam).
The active PRD is a markdown file (docs/prd/active.md). A structured plan file (epics/stories/tasks) is derived from it and synced idempotently to GitHub Issues and Project 7. Re-running the sync does not create duplicates or orphaned cards. The board is never edited by hand for scope changes; the PRD is.

FR-2 — Daily planning gate.
At session start, the PRD's "Today's outcome" section is updated with a done-state sentence and an evidence sentence ("what observable behavior proves this is achieved"). The plan is committed before execution begins.

FR-3 — Execution guardrails.
Agent scope is fenced to specific files/modules for the session. Pre-commit and pre-push hooks remain the first verification layer (lint, fast tests, secret detection).

FR-4 — Independent verification (generator ≠ verifier).
At least one non-trivial change per session is verified by a fresh-context reviewer that does not see the implementation rationale. The verifier's disagreement with the author's own read is logged as a high-value signal.

FR-5 — DORA event emission.
Every production deployment emits: lead_time_start (earliest commit), deploy_timestamp (ArgoCD sync complete), change_failure boolean, and MTTR start/stop. Lead time is computed as deploy_timestamp − first_commit_timestamp.

FR-6 — Learning log (inline in this PRD).
Each session appends one line per gate to the **Learning Log** section below. The next session's planning gate must reference one prior log entry — either "acted on" or "explicitly deferred with reason." A weekly read of the last five entries produces exactly one process change.

6. Success metrics (DORA-first)

Metric Definition in Fawkes Baseline (to capture in week 1) 30-day target
Lead time for changes First commit → ArgoCD sync complete Not yet measured Instrumented and trending
Deployment frequency ArgoCD sync events per day Multiple/day (GitOps-style) Stable or increasing
Change-failure rate Deployments requiring rollback or hotfix ÷ total deployments Not yet measured Baseline + one improvement
MTTR Incident open → service restored Not yet measured Baseline + one improvement
Plan–board agreement PRD items with matching Project 7 cards ÷ total PRD items Unknown (drifted) 100% for active cycle

Supporting metric: clone-to-running time on Path A stays ≤ 20 minutes.

7. Dependencies and constraints

· GitHub Actions + ArgoCD: the DORA instrumentor requires ArgoCD sync events to be reachable from Actions (webhook or API). If not reachable, that integration is the first technical dependency.
· Single-operator constraint: every gate must be executable in minutes, not hours. No gate may require a second human.
· No compliance/audit constraints currently, so automation can be aggressive — but the generator≠verifier principle is still enforced by process, not by tooling alone.
· Composability constraint: changes to the core platform must not break the Path 0 Docker-stack experience or the golden-path validation contract.

8. Risks and mitigations

Risk Mitigation
Board sync creates a third source of truth Only the PRD is edited; sync is idempotent; a drift check fails CI if board ≠ PRD.
DORA instrumentation captures merge time instead of deploy time Anchor lead time to ArgoCD sync completion, not GitHub merge.
Learning log becomes a journal nobody reads Cap at one line per gate; weekly read changes one thing; no entry without a gate reference.
Solo-dev verification collapses into self-review Fresh-context verifier is mandatory for one change/session; log disagreements.

9. Open questions

1. Does the active PRD live as docs/prd/active.md today, or only in the owner's head / a separate doc?
2. Are ArgoCD sync events already reachable from GitHub Actions, or is that the missing link for FR-5?
3. Should the Dojo curriculum be treated as a product surface in this PRD (with its own success metric), or as supporting documentation for now?

---

## Today's Outcome (Updated Each Session)

**Done-state:** <One sentence: what observable behavior proves today's goal is achieved>
**Evidence:** <Command output / CI run / ArgoCD sync / Grafana screenshot that proves it>

*Update this at session start before touching code. Commit the PRD with this change.*

---

## Learning Log (Append Each Session)

- **Plan gate:** <observation or "deferred: reason">
- **Execute gate:** <observation or "deferred: reason">
- **Verify gate:** <observation or "deferred: reason">

*Append at session end. Next session must reference one entry.*

---

## Open Questions (Resolve to Close Cycle)

1. **ArgoCD sync events from GitHub Actions?** — Needed for FR-5 DORA emission. If not reachable, that's the first technical dependency.
2. **Dojo as product surface?** — If yes, add Dojo success metric to §6. If no, keep as supporting documentation.

*Resolve these to tighten FR-1 and FR-5 into exact acceptance criteria.*
