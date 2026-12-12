# Spec (provisional): production-grade progressive delivery, portal-gated promotion

**Epic:** #1806 | **Parent plan:** [`../client-scale-delivery/plan.md`](../client-scale-delivery/plan.md) (Goal 2, #2356)
| **Status:** approved by the owner on 2026-12-12, with decisions P1 to P4 below. Work waits for Beta (#1805) to close. Status lives on [Project #7](https://github.com/users/paruff/projects/7), not here.

This spec is a draft of #1806's scope. It is **not approved** and creates no issues. The
owner approves it, or replaces it, once Beta (AC-BETA-01 to 07) closes and #2355 teaches
what Goal 2 needs. Nothing here has been observed on a cluster; every "exists today" line
was read from the repo at the time of writing and must be re-checked before the plan.

## Source requirements (from #1806)

1. Production traffic split old/new by a mesh or ingress, not all-or-nothing.
2. Staging chaos-test completion triggers a notification and a Backstage prompt; production
   rollout waits for explicit human approval, recorded with an audit trail.
3. Five DORA-family metrics (deployment frequency, lead time, change failure rate, failed
   deployment recovery time, reliability) from real production data on one dashboard. Rework
   rate is shown separately and not labelled DORA.
4. An error-budget breach rolls back automatically.

## Decisions (owner, 2026-12-12)

| ID | Question | Answer | Why |
| --- | --- | --- | --- |
| P1 | Mesh or ingress for the traffic split? | ingress-nginx canary weights via Argo Rollouts | Both are already in `platform/apps/`. A mesh (Istio, Linkerd) adds a control plane for one capability. Revisit only if per-service mTLS is needed for another reason |
| P2 | Where does approval live? | A Backstage scaffolder action or plugin that calls GitHub (an environment approval or a reviewed PR), so GitHub holds the audit record | Reuses the Beta approver role (AC-BETA-04) and GitHub identity; Backstage stores no approval state of its own |
| P3 | Production cluster | AKS, until further notice. No separate production cluster is built for this epic | Supersedes the earlier draft's assumption. Note AKS is planned to come down after the Production release, so evidence runs must be captured while it is up |
| P4 | Reliability definition | Availability SLI per service with a 30-day SLO, as a PromQL rule | Matches ADR-038 (PromQL rules, no DevLake) |

## Design

### 1. Traffic split (criterion 1)

Argo Rollouts `canary` strategy with `trafficRouting.nginx`, steps 10% → 50% → 100% with
analysis between steps. Blue/Green stays available for services that cannot run two versions
at once. The golden-path charts expose the strategy as a value; production overrides live in
the environment overrides, not base `values.yaml`. #2322 (canary aborts healthy rollouts)
must be fixed first.

### 2. Portal-gated promotion (criterion 2)

Flow: staging chaos run (Chaos Mesh) passes → a promotion request is opened (GitHub
deployment waiting on a protected environment) → Backstage shows a "Promote to production"
prompt on the component page and notifies the approver → an approver, holding the Beta
approver role, approves or rejects in the portal → the decision, approver identity and time
are written to the GitHub deployment record and emitted as a span/metric → ArgoCD syncs
production only after approval. A Slack message may mirror the prompt but is never the
control. Depends on Backstage behind HTTPS and sign-in (#2629, #2437).

### 3. Metrics (criterion 3)

Existing rules in `platform/apps/prometheus/rules/dora.yml` cover deployment frequency, lead
time, change failure rate, outage age and rework rate. To add: failed-deployment recovery
time from incident open/close timestamps, and the availability/SLO rule for reliability.
Use the dora-metrics and promql-rule-audit skills; add `promtool` tests first. One Grafana
dashboard shows the five, with rework rate in its own, differently labelled panel. Panels
must read production series only.

### 4. Automatic rollback (criterion 4)

An Argo Rollouts `AnalysisTemplate` queries the error-budget burn rate (the
slo-burn-rate-alert multi-window rules). A breach aborts the rollout and returns traffic to
the stable version with no human action. The abort emits the same deployment event used for
change failure rate and recovery time.

## Acceptance criteria (mirror #1806, each needs evidence)

- **AC-P3-01** A production deploy cannot proceed without an approval given in Backstage;
  the GitHub record names the approver and time. Evidence: a deploy that waited, and one
  that was rejected.
- **AC-P3-02** A production rollout holds at 10% and 50% for a measurable period. Evidence:
  the Rollout's step history and the ingress weights during the run.
- **AC-P3-03** The five metrics show real production values on one dashboard, rework rate
  separate. Evidence: a Grafana screenshot from a live query, plus the `promtool` tests.
- **AC-P3-04** A forced error-budget breach during a rollout aborts it with no human
  action. Evidence: the AnalysisRun and the stable version serving 100% afterwards.

## Prerequisites

Beta closed (#1805); a lasting production cluster (P3); #2322; #2629; the approver role
(#2190); a decision on P1 to P4.

## Out of scope

Multi-cloud, EKS, serverless (C3) and the rest of Goal 2. Each gets its own spec.
