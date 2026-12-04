# Plan: stop Prometheus being killed by its liveness probe

Traces to the acceptance goal paruff/fawkes#2636. On `fawkes-dev-aks` the
Prometheus pod was 1/2 Ready with 36 restarts: at its 500m CPU limit it missed
the 3s liveness probe during WAL replay and was killed before head compaction
finished, so the WAL kept growing.

## Verification Strategy

- Red first (observed): `kubectl get pod -n monitoring prometheus-prometheus-prometheus-0`
  shows 1/2 and a rising restart count; events show liveness timeouts.
- Green after ArgoCD syncs the merged change: the pod is 2/2, restarts stop
  climbing, and `make validate-plane-observability` plus the AT-E1-012
  component health check report Prometheus ready.
- Requests are unchanged; only limits rise (1500m CPU, 2Gi memory), so scheduling
  on the small dev node pool is unaffected.
