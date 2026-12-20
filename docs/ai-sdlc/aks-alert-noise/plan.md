# Plan: stop AKS control-plane and throttling alert noise

Found in the alert channel on 2026-12-19. `KubeSchedulerDown`, `KubeControllerManagerDown` and `KubeProxyDown`
have fired as critical since at least 2026-12-12, and `CPUThrottlingHigh` for node-exporter and the Grafana
dashboard sidecar around the clock.

AKS runs the scheduler, controller manager and etcd for us and does not expose them; kube-proxy's metrics listen
on localhost. kube-prometheus-stack 93.11.1 still creates their scrape configs and `absent()` rules while
`kubeControllerManager`, `kubeScheduler`, `kubeProxy` and `kubeEtcd` are enabled. The existing
`defaultRules.rules.kubeScheduler: false` has no effect: the chart reads `kubeSchedulerAlerting`.

Change, in `platform/apps/prometheus/prometheus-application.yaml`: disable the four components; raise the CPU
limit of `prometheus-node-exporter` from 100m to 250m and of the Grafana sidecar from 100m to 200m. Requests are
unchanged, so scheduling and `KubeCPUOvercommit` are unaffected.

## Verification Strategy

- `tests/unit/test_aks_alert_noise.py` (6 tests): red on main, green on this branch.
- After Argo CD syncs `prometheus-stack`: the three `*Down` alerts and `CPUThrottlingHigh` for those containers
  resolve in the alert channel, and Prometheus has no `kube-scheduler`, `kube-controller-manager`, `kube-proxy`
  or `kube-etcd` targets.
