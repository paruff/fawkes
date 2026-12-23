# Plan: kube-state-metrics v2.20.0 to v2.21.0

Traces to AC-BETA-06 (no known P0 security issues), issue #3120, epic #3228. The owner approved it on 2026-12-23.

Trivy (HIGH and CRITICAL, linux/amd64, 2026-12-23): v2.20.0 has the critical CVE-2026-37236 in grpc-gateway. v2.21.0
has no high or critical finding. It was released on 2026-12-09, so it is past the 7-day wait of ADR-040.

Only the image tag changes. kube-prometheus-stack stays on 93.11.1, whose default is v2.20.0: the charts that default to
v2.21.0 are newer majors, still being weighed under #1735. Drop the override when the chart's default catches up.

v2.21.0 has breaking changes. None reaches us: we pass no `--config` file or allowlist, and the metrics whose labels
changed are not used by our rules, our dashboards or the chart's own rules.

`scripts/dev-up.sh` clusters keep the chart's default, as they do for Grafana.

## Verification Strategy

- `tests/unit/test_kube_state_metrics_image.py`, written red first: the tag is v2.21.0.
- `helm template` of chart 93.11.1 with our values, before and after: the image line is the only difference.
- Both versions side by side on k3s v1.37.2 with the rendered manifests (2026-12-23): both Ready with no restarts. No
  metric or label disappeared; `kube_job_status_failure_reason` and `kube_replicaset_status_available_replicas` are new.
  The cluster was nearly empty, so metrics for kinds it did not hold were not compared.
- After the sync: the `kube-state-metrics` target is up (`tests/smoke/test_prometheus_stack.py`), and
  `scripts/aks-image-findings.sh --release-gate` no longer lists the image.
