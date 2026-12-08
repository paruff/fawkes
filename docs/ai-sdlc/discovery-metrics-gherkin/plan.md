# Plan: discovery-metrics stays Gherkin, with real steps that run in CI

KL-19, paruff/fawkes#2711. The old feature had 34 scenarios; `discovery_metrics_steps.py` (1004 lines) asserted something
real in 63 of 156 steps. Like the research-insights (#2856) and analytics-dashboards (#2858) features, it moves next to
its service (`services/discovery-metrics/tests/acceptance/`) and runs in `service-python-tests.yml`.

The feature is rewritten as 9 business-readable scenarios against the real service, with SQLite standing in for
PostgreSQL (the session factory is swapped; every endpoint and the Prometheus exporter run unchanged):

- passes now: health; an interview scheduled then completed (and counted in the last 7 days); an insight captured from
  an interview and validated a week later (time to validation 7 days); an experiment linked to a validated insight and
  completed with its return; a feature from proposal to shipment (days to validate and ship) and its adoption; the
  validation rate (7 of 10 is 70%, in the API and in Prometheus); the average experiment return (116.67%); every metric
  the Grafana dashboard charts is exported by the service, and the dashboard refreshes every 30 seconds.
- `@known-gap-2867`, a strict xfail: discovery velocity is never calculated (paruff/fawkes#2867).

Not ported, and why:

- Deployment, replicas, pod readiness, ingress/TLS, ServiceMonitor scraping, resource use, pod failure and PDB, database
  outage and reconnect, Backstage link: the app is in `platform/apps-deferred/`, so there is no cluster to check. When it
  is promoted, these become read-only checks in `tests/smoke/`.
- Swagger UI, "all panels display current values", "charts show percentages", "categories grouped correctly",
  "data-driven decision making", README sections: steps that set a flag or checked nothing that could fail.
- Postgres-only behaviour (enum storage, timezone handling) is not covered by SQLite; stated in the fixture.

## Verification Strategy

- 8 scenarios pass, 1 strict xfail; `--runxfail` fails it on its own assertion (`None == 2`).
- Red: in `app/main.py` the validation rate (x90), time to validation (+1 day) and time to ship (-1 day), in
  `app/prometheus_exporter.py` the average return (+1) and the `discovery_interviews_last_7d` name, each failed its
  scenario (6 scenarios failed, the dashboard one on the renamed metric); the dashboard refresh set to `1m` failed the dashboard scenario. All restored.
- The old `tests/bdd` feature and step file are deleted in a follow-up PR, to keep each PR under 400 lines.
