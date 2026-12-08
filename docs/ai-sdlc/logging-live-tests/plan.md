# Plan: centralized-logging BDD feature becomes live checks

KL-19, paruff/fawkes#2703. `centralized-logging.feature` (9 scenarios) described container logs reaching Loki with
Kubernetes context. Its steps grepped the collector config for words like `k8sattributes`. The config itself is already
unit-tested (`tests/unit/test_otel_collector_config.py`, `test_otel_filelog_cri.py`), and the collector's health,
ports and zpages are in `tests/smoke/test_otel_collector.py`, so this slice adds only what reaches Loki.

Change: `tests/smoke/test_logging.py` (`make test-live`, read-only): Loki ready; recent logs from `monitoring` are in
Loki with pod, namespace and container; a namespace query runs in under 3 s (Loki's own `execTime`); Grafana's Loki
datasource points at the Loki service.

Found, not fixed: `k8sattributes` never matches a log to its pod (log-record vs resource attributes), so no log has
its deployment name or app labels and every stream is `service_name="unknown_service"`. Strict `xfail`,
paruff/fawkes#2834.

Not ported: multi-tenancy (Loki runs with `auth_enabled: false`; per-namespace isolation is a design decision, not a
test gap); outage buffering (retry and queue settings are unit-tested; a live outage would mutate the cluster); log
volume dashboard (none exists). Superseded `platform/apps-deferred/opensearch` docs still name the old feature; they
describe the replaced stack and are left as is.

## Verification Strategy

- `fawkes-dev-aks`: 4 pass, 1 xfail. `k3s-lan` has no Loki (its collector exports to a service that does not exist),
  so the Loki tests fail there; the LAN release gate does not run this file.
- Red: querying a namespace that does not exist failed the log test; restored.
