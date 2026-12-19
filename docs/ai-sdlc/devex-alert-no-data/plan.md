# Plan: no DevEx health score without data

Found in the alert channel on 2026-12-19. Since the DevEx PrometheusRule went live (#3272, 08:20Z),
`DevExHealthScoreCritical` and `DevExHealthScoreLow` have fired every 4 hours with "health score (0)".

With no data in any SPACE dimension, `calculate_devex_health_score` returns a placeholder 0.0 and `/metrics`
exported it as `space_devex_health_score 0`. The other survey gauges (NPS, satisfaction, burnout, flow days)
already leave out their sample when there is no value.

Change: the per-dimension scoring moves into `_dimension_scores()`. `/metrics` keeps the gauge's `# HELP` and
`# TYPE` lines and writes the sample only when at least one dimension has data. `calculate_devex_health_score()`
and the JSON health endpoint are unchanged.

## Order of operations

The alerts stop only once the new image is built and the pinned tag in `platform/apps/space-metrics/` is bumped.

## Verification Strategy

- `services/space-metrics/tests/test_collectors_and_api.py`: `test_no_data_exports_no_health_score` (empty
  database, no sample) and `test_data_exports_the_health_score` (one performance row, `space_devex_health_score 100.0`).
- Existing `test_api_contract.py::test_prometheus_metrics_are_exposed` (gauge declared without a value) and
  `tests/unit/test_devex_dashboard.py` (reads `# TYPE` lines) still pass.
- After the image tag bump: `curl` on the service's `/metrics` shows no `space_devex_health_score` sample while the
  database has no data in the last hour, and the two DevEx alerts resolve in the alert channel.
