# Fix python-fawkes-path ServiceMonitor (#1942)

## Problem

The python-fawkes-path ServiceMonitor exists in the gitops repo but isn't being picked up by prometheus-operator. This prevents the canary promotion path from being verified (metrics passing).

## Root Cause

The ServiceMonitor in the gitops repo may have:
1. Wrong label selector for prometheus-operator to pick it up
2. Wrong namespace
3. Missing `prometheus` label on the ServiceMonitor
4. Prometheus operator not watching the namespace

## Fix Required

1. **Check the gitops repo** (`paruff/python-fawkes-path-gitops`) for the ServiceMonitor manifest
2. **Verify labels**: ServiceMonitor needs `prometheus: kube-prometheus-stack` or similar label
3. **Verify namespace**: ServiceMonitor should be in the same namespace as the service (`fawkes`)
4. **Verify prometheus-operator config**: Check that `serviceMonitorSelector` matches

## Expected ServiceMonitor (in gitops repo)

```yaml
apiVersion: monitoring.coreos.com/v1
kind: ServiceMonitor
metadata:
  name: python-fawkes-path
  namespace: fawkes
  labels:
    app: python-fawkes-path
    prometheus: kube-prometheus-stack  # Critical label!
spec:
  selector:
    matchLabels:
      app: python-fawkes-path
  endpoints:
  - port: http
    path: /metrics
    interval: 30s
```

## Verification

- [ ] ServiceMonitor created in `fawkes` namespace
- [ ] ServiceMonitor has `prometheus: kube-prometheus-stack` label
- [ ] Prometheus targets show `python-fawkes-path` as `up`
- [ ] Canary promotion path verified with real metrics

## Action Required

This fix requires access to the gitops repo (`paruff/python-fawkes-path-gitops`) and the live cluster to verify Prometheus scraping.
