# Plan: DevEx alerts use the metrics space-metrics emits (#2848, alerts part)

`platform/apps/prometheus/devex-alerting-rules.yaml` used names that
`services/space-metrics/app/metrics.py` does not emit, so 11 alerts could never fire. The owner
decided on 2026-12-10 in #2848: the service's names win, the alias file is deleted rather than
loaded, and the `team` label goes.

This PR:

- Renames each alert expression with a real source to the emitted name, for example
  `space_cognitive_load_avg` to `space_cognitive_load`.
- Moves the burnout, change failure rate and AI adoption thresholds to the service's 0-100 scale
  (`0.30` becomes `30`), and prints those values with `%` instead of `humanizePercentage`, which
  expects a 0-1 ratio.
- Removes the four alerts with no usable source: `BuildSuccessRateLow` and `LowPlatformEngagement`
  (nothing emits them), and `LowFlowStateAchievement` and `LowCrossTeamCollaboration` (the service
  reports days per week and a PR count, not a percentage, so the threshold would be a new decision).
- Removes `{{ $labels.team }}` from alert text, since the service stores no team.
- Deletes `platform/apps/prometheus/space-metric-aliases.yaml`, which nothing referenced.

Not in this PR: converting the rules to a `PrometheusRule` and loading them (a separate PR; its
strict `xfail` stays), and the dashboard (PR 3248 and a part 2).

## Verification Strategy

```bash
uv run --no-project --python 3.13 --with pytest --with pytest-asyncio --with pyyaml --with jinja2 \
  --with jsonschema python -m pytest -q tests/unit/test_devex_dashboard.py
promtool check rules <the devex-alerts.yaml data key, extracted>
```

- Red first: with the test changes only, 3 tests failed on `main` (alert names never emitted,
  a `0.30` threshold on a 0-100 metric, alert text using `$labels.team`).
- Green: 6 passed, 3 xfailed (two dashboard items, PrometheusRule).
- `promtool check rules` (Prometheus 3.5.4): `SUCCESS: 12 rules found`, down from 16 on `main`.
- Not verified in a running Prometheus: the rules are not loaded anywhere until the
  PrometheusRule PR.
