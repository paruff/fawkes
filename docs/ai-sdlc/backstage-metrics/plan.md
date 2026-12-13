# Plan: Prometheus stops scraping Backstage (#2719)

Backstage's `/metrics` serves the app shell as HTML, so the chart's ServiceMonitor was a target
that could never be `up`: `received unsupported Content-Type "text/html"`. Both pods on AKS reported
`up == 0`, and the platform-components dashboard showed `Backstage Status` as DOWN against a job
name (`backstage-metrics`) that was never the job in Prometheus either.

The owner decided on 2026-12-10 that Fawkes stops scraping Backstage now; enabling its metrics
endpoint is a separate feature.

- `platform/apps/backstage/backstage-application.yaml`: `metrics.serviceMonitor.enabled` is `false`
  (the Argo CD `Application` change the owner approved).
- `platform/apps/prometheus/platform-components-health-dashboard.yaml` and
  `platform/apps/grafana/dashboards/platform-components-health-dashboard.json`: the
  `Backstage Status` panel is gone and the `Component Response Times` job filter is
  `argocd-server-metrics` alone. Both files still parse as JSON, 23 panels each.
- `platform/apps/grafana/dashboards/README.md`: the two lines that described the Backstage panel
  and named the job, so `git grep backstage-metrics -- platform` prints nothing.
- `tests/unit/test_backstage_values.py`: `test_metrics_service_monitor_is_enabled` asserted the
  value this issue reverses, and it failed the pre-push suite. It is now
  `test_metrics_service_monitor_is_off` with the reason in its docstring. No test was deleted or
  skipped.

The strict `xfail` on `test_every_scrape_target_is_up` stays: it tests the live cluster and can only
come off after the target has actually disappeared (follow-up).

## Verification Strategy

```bash
python3 - <<'E'
import pathlib, re
app = pathlib.Path("platform/apps/backstage/backstage-application.yaml").read_text()
assert re.search(r"serviceMonitor:\n\s+enabled: false", app), "Backstage is still scraped"
dash = pathlib.Path("platform/apps/prometheus/platform-components-health-dashboard.yaml").read_text()
assert "backstage-metrics" not in dash, "a panel still queries backstage-metrics"
E
! git grep -n 'backstage-metrics' -- platform
```

- Red first: the assertion in the issue's block failed on `main` — `enabled: true` in the
  Application and three `backstage-metrics` hits under `platform/` (both dashboards and the
  dashboards README).
- After the change: the block exits 0, `git grep` prints nothing, both dashboards still load as
  JSON with the Backstage panel absent, and `pytest tests/unit/test_backstage_values.py` →
  `14 passed`.
- The smoke test cannot run here (it needs a cluster); the `xfail` is deliberately left in place.
- No other scrape target was touched, so the stop rule did not fire.
