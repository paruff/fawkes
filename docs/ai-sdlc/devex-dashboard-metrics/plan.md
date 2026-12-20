# Plan: DevEx dashboard queries the metrics space-metrics emits (#2848, dashboard part 1)

`platform/apps/grafana/dashboards/devex-dashboard.json` and its ConfigMap copy
`platform/apps/prometheus/devex-dashboard.yaml` queried names that `services/space-metrics/app/metrics.py`
does not emit, and filtered every panel on a `team` label the service does not store. The owner
decided on 2026-12-10 in #2848: the service's names win, and the `team` filter goes.

This PR, in both copies of the dashboard:

- Renames every query that has a real source to the emitted name, for example
  `space_friction_incidents_total` to `space_friction_incidents` and
  `space_avg_review_time_hours` to `space_review_time_hours`.
- Drops the `* 100` on burnout, change failure rate and AI adoption: the service already reports
  those as 0-100 (`services/space-metrics/app/models.py`).
- Deployment Frequency reads the `space_deployment_frequency` gauge (deployments per day), not
  a `rate()` over a counter that does not exist.
- Cross-Team PRs and Flow State now show what the service reports, a PR count and days per week,
  with titles, units and descriptions to match.
- Removes the `team` template variable, every `team=~"$team"` selector and `by (team)`.
- Adds a test that the ConfigMap copy stays identical to the JSON file.

Not in this PR (part 2): removing the panels with no source (the five SPACE dimension scores,
survey response rate, build success rate, code reviews, platform engagement, documentation
contributions) and the Deployments and Incidents annotations, which also have no source. The
strict `xfail` on `test_every_dashboard_metric_is_emitted` stays until then. Alerts and rule
loading are separate PRs.

## Verification Strategy

```bash
uv run --no-project --python 3.13 --with pytest --with pytest-asyncio --with pyyaml --with jinja2 \
  --with jsonschema python -m pytest -q tests/unit/test_devex_dashboard.py
```

- Red first: with the test changes only, 3 tests failed on `main` (a `team` template variable,
  queries filtering on `team`, and 23 query names the service never emits).
- Green: 5 passed, 3 xfailed (dashboard part 2, alert names, PrometheusRule).
- Not verified in Grafana: no access to a running Grafana from this session.
