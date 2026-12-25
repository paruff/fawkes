# Plan: production-grade progressive delivery

**Traces to:** [`intent.md`](intent.md) → [`spec.md`](spec.md) | **Epic:** #1806
| **Status:** lives on [Project #7](https://github.com/users/paruff/projects/7), not here.

Nothing starts until Beta (#1805) closes. Each issue holds its own files, steps and exit
criteria. The rollout, rule and gate issues are small; none is over two days of agent work.

## Issues

| Issue | Spec § | Criterion | Route |
| --- | --- | --- | --- |
| #3029 Canary steps through ingress-nginx | 1 | AC-P3-02 | Claude Code |
| #3030 Burn-rate AnalysisTemplate aborts a bad rollout | 4 | AC-P3-04 | Claude Code |
| #3031 Availability SLO rule (Reliability) | 3 | AC-P3-03 | opencode |
| #3032 Failed-deployment recovery time rule | 3 | AC-P3-03 | opencode |
| #3033 Five-metric dashboard, rework rate separate | 3 | AC-P3-03 | opencode |
| #3034 Protected GitHub environment approval | 2 | AC-P3-01 | Claude Code (security, human review) |
| #3035 Backstage promote prompt and notification | 2 | AC-P3-01 | Claude Code |
| #3036 Passing staging chaos run opens the request | 2 | AC-P3-01 | Claude Code |

## Order

| Issue | Depends on | Why |
| --- | --- | --- |
| #3029 | Beta closed | Needs the production Rollout path |
| #3030 | #3029 | Analysis runs inside the canary steps |
| #3031, #3032 | — | Rules are independent of the rollout |
| #3033 | #3031, #3032 | Panels need the series |
| #3034 | #2190 (approver role) | Uses the Beta role |
| #3035 | #3034, #2629 | Calls the approval; needs Backstage behind HTTPS and sign-in |
| #3036 | #3034 | Opens the request the approval answers |

## Verification Strategy

- Metric rules (#3031, #3032): `promtool test rules` over `tests/prometheus/` passes, red before each rule and green
  after, with a negative control that breaks the rule's key condition and fails a test. On AKS, each rule returns a value
  for a real production series (link the query result on the issue).
- The other issues name their own evidence in their exit lines above.

## Risks

| Risk | Mitigation |
| --- | --- |
| AKS comes down after the Production release (P3) | Capture each AC's evidence while it is up, and link it on the issue |
| #3034 changes workflows and approvals | A human reviews it (`AGENTS.md` §6) |
| Backstage still closed (#2629) | #3035 waits; #3034 can be proven with the GitHub UI first |

## Verification Strategy

- Metric rules (#3031, #3032): `promtool test rules` over `tests/prometheus/` passes, red before each rule and green
  after, with a negative control that breaks the rule's key condition and fails a test. On AKS, each rule returns a value
  for a real production series (link the query result on the issue).
- The other issues name their own evidence in their exit lines above.

## Progress

- 23 Dec 2026: #3032, failed deployment recovery time from change-caused incidents (owner, option 1): `dora:fdrt_hours:avg30d` and `_by_app` in `rules/dora.yml` and the live Prometheus values, with promtool tests in `tests/prometheus/dora_cfr_incidents_test.yml`.
- 25 Dec 2026: #3724, a sync or controller restart during an outage ended the alert that #3032 reads, which recorded a false recovery. `ArgoCDAppDegraded` is now one alert per app; the promtool test in `tests/prometheus/dora_cfr_incidents_test.yml` runs it from `argocd_app_info`.
- 23 Dec 2026: #3031, availability per production service from ingress-nginx requests (owner, option 1), with a 99.5% 30-day SLO: `dora:availability:ratio30d_by_service` and its error budget, in `rules/dora.yml` and the live values, with promtool tests. It needs the ingress-nginx ServiceMonitor on (separate PR) and production traffic (#3556) before it has a value.
- 25 Dec 2026: #3725, the availability rule grouped by `service`, which on the live metric is always the ingress controller. It now groups by the backend in `exported_service`, and the promtool inputs use the live labels.
- 24 Dec 2026: #3033, the DORA dashboard's top row now has the five metrics: Failed Deployment Recovery Time reads `dora:fdrt_hours:avg30d` and Reliability reads `dora:availability:ratio30d_by_service`, beside Current Outage Age. Rework rate moved to its own row, labelled without DORA. `tests/unit/test_dora_rules_and_dashboards.py` checks both. Not yet seen live (unverified): both panels stay empty until a change-caused incident clears and production ingress traffic exists.
