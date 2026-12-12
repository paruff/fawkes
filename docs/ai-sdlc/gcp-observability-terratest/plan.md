# Plan: gcp-observability BDD feature moves to Terratest

KL-19, paruff/fawkes#2709. Maintainer decision: cloud-provider specs move to Terratest. `gcp-observability.feature`
(33 scenarios) had steps that searched `.tf` and YAML files for words.

Change: `tests/terratest/gcp_observability_test.go`, all `...Validation` tests, so `make terraform-test` and the
`terraform-tests.yml` CI job run them with no GCP account (a provider override with a fixed token in a temp copy):

- `TestGCPMonitoringPlanValidation`: the four dashboards' display names, the critical, warning and cost topics, the
  Mattermost and cost-collector push subscriptions, each of the eight alert policies notifying the channel of its
  severity, the failed-pod and API-error log metrics feeding their policies' filters, and the API-server uptime check.
- `TestGCPLoggingPlanValidation`: the four sinks and their destinations, BigQuery partitioned tables with a 90-day
  expiry, the log bucket's Nearline 90 / Coldline 365 / delete 730 lifecycle, the push subscription for an external
  log consumer, and the four log-based metrics.
- `TestGCPObservabilityKnownGapValidation` (asserts each gap, fails once fixed): no root module calls these modules,
  and the collector config fails `validate` with its pinned image. paruff/fawkes#2852.

The feature named log metrics `fawkes_prod_*`; the modules name them `<cluster>_<metric>` (`fawkes-prod_*`)
consistently and the alert filters reference them, so the tests follow the code.

Not ported: everything needing a live project (metrics flowing, traces in Jaeger or Cloud Trace, cost data and
anomalies, Workload Identity on running pods, SLOs). GCP is not the active cloud. Documentation and "configuration is
valid" scenarios only checked that words or files existed; `terraform validate` already runs in `gcp_modules_test.go`.
The helpers duplicate two small functions from #2851 so the PRs merge independently (code comment says so). The
feature and its step file are deleted with #2714 (size gate).

## Verification Strategy

- All three tests pass (two offline plans, about 5 s each).
- Red: a critical policy sent to the warning channel, a lifecycle age changed, the BigQuery expiry set to 30 days, and
  an alert filter pointed at another metric each failed the matching subtest; restored.
- Collector: `opentelemetry-collector-contrib:0.92.0 validate` on the committed config fails (unknown `jaeger`
  exporter and `googlecloudmonitoring` receiver), run in Docker.
