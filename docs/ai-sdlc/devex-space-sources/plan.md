# Plan: where the DevEx dashboard's SPACE data should come from (#2848, research)

The owner asked on 2026-12-18 to keep the 7 empty SPACE panels and both annotations, and to find
where their data should come from. This is that research. It changes no code.

## Why 7 panels for 5 SPACE dimensions

Two panels show all five dimension scores: "SPACE Dimensions Status" (id 3) and "SPACE Dimensions
Trend (30 days)" (id 62). The other five each show one metric inside a dimension: Survey Response
Rate (Satisfaction), Build Success Rate (Performance), Code Reviews and Platform Engagement
(Activity), and Knowledge Sharing (Communication).

## The bigger finding: only one dimension has a writer

`services/space-metrics` keeps one table per dimension (`app/models.py`), but only
`space_efficiency` is ever written: by `POST /api/v1/friction/log` and
`POST /api/v1/surveys/pulse/submit` (`app/main.py`). Nothing in the repository inserts into
`space_satisfaction`, `space_performance`, `space_activity` or `space_communication`.
`services/devex-survey-automation` posts only pulse surveys, and no Argo CD Application deploys it.
So most series the service does emit are also empty, not only the 7 panels. That isn't verified on
the cluster: a Grafana or Prometheus check would confirm it.

## Proposed source for each item

| Item | Proposed source | Exists today |
|---|---|---|
| Dimension scores (panels 3, 62) | Emit `space_<dimension>_score` from the per-dimension scores `calculate_devex_health_score` already computes in `app/metrics.py` | Computed, not emitted |
| Build Success Rate (24) | Tekton PipelineRuns by `status`: `tekton_pipelines_controller_pipelinerun_duration_seconds_count`, already scraped for the DORA rules | Yes, in Prometheus |
| Deployments annotation | `argocd_app_sync_total{phase="Succeeded"}`, the DORA deployment source (`rules/dora.yml`). The owner named GitHub Actions; their runs aren't in Prometheus today | Argo CD: yes. GitHub Actions: no |
| Incidents annotation | `ALERTS{alertname="ArgoCDAppDegraded"}`, the DORA MTTR source | Yes, in Prometheus |
| Code Reviews (34), Knowledge Sharing (44) | GitHub: reviews per PR, and commits under `docs/`. Needs a GitHub collector in space-metrics, or the existing Tekton GitHub EventListener forwarding events | No collector |
| Survey Response Rate (13) | Survey responses ÷ active developers. Needs `devex-survey-automation` deployed and writing satisfaction results | Service not deployed |
| Platform Engagement (36) | Backstage usage. Backstage's metrics endpoint is off (#2719); analytics is set up for Plausible only | No |

## Suggested order

1. Emit the five dimension scores. A small change in one service, and two panels fill as soon as any
   dimension has data.
2. Point Build Success Rate and both annotations at the Tekton, Argo CD and ALERTS series that
   Prometheus already has, using direct PromQL in the dashboard, not new `space_*` names.
3. Decide how GitHub activity reaches space-metrics (a collector or forwarded events). That also fills
   the Activity and Communication metrics the service already names.
4. Deploy `devex-survey-automation`, or drop the survey panels until there's a survey.
5. Platform Engagement waits on #2719.

## Verification Strategy

Research only: every claim above cites the file it came from. Before any of it is built, confirm on
the cluster (Grafana Explore or `/api/v1/query`) that the four `space_*` tables other than
efficiency are empty, and that the Tekton, Argo CD and ALERTS series named here have data.
