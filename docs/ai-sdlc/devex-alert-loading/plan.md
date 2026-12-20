# Plan: load the DevEx alerts as a PrometheusRule (#2848, rule loading)

The DevEx alerts were a `ConfigMap` in `platform/apps/prometheus/`. The Prometheus Operator loads only
`PrometheusRule` objects, and no Argo CD Application syncs that folder, so they never reached Prometheus.

Follows PR 3249. This PR moves the rules, with their groups unchanged, to
`platform/apps/space-metrics/devex-alerting-rules.yaml` as a `PrometheusRule`, and lists the file in that
folder's `kustomization.yaml`. The space-metrics Application already syncs the folder, including its
`ServiceMonitor`, so no Argo CD Application changes. `ruleSelectorNilUsesHelmValues: false` selects the rule.
It also removes the strict `xfail` on `test_alerts_are_a_prometheus_rule` and adds a test that the
kustomization lists the file.

## Verification Strategy

- `pytest tests/unit/test_devex_dashboard.py`: red first, 6 failed with the file missing; then 10 passed, 1 xfailed.
- The parsed rule groups are identical to PR 3249's ConfigMap data.
- `promtool check rules` on `spec.groups` (Prometheus 3.5.4): `SUCCESS: 12 rules found`.
- `kustomize build platform/apps/space-metrics` (v5.7.1) renders one `PrometheusRule` with 12 rules in
  `fawkes`, and none without the kustomization line.
- Not verified: that a running Prometheus loads the `devex_health` group (`/api/v1/rules` after sync).
