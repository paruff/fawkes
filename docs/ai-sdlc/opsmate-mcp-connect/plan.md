# Plan: opsmate MCP servers connect to the cluster and Prometheus

Relates to #2724. `opsmate-prometheus` started but had nothing to query: nothing listened on `localhost:9090`.
`scripts/mcp/opsmate.sh` now starts a `kubectl port-forward` to `monitoring/prometheus-prometheus` on
`fawkes-dev-aks` when 9090 is free, and stops it when the server exits. The kube context `mmm4` was renamed
`k3s-lan`; `scripts/session.sh` and its bats test use the new name.

## Verification Strategy

- `prom_query count(up)` through the wrapper returned 64 series, and the port-forward was gone after exit.
- `k8s_get_nodes` through the wrapper listed the 3 AKS nodes.
- `bats tests/bats/unit/test_session.bats` has no failures; `shellcheck scripts/mcp/opsmate.sh` is clean.
