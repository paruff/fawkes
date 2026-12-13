# Plan: opsmate MCP servers connect to the cluster and Prometheus

Relates to #2724. `opsmate-prometheus` started but had nothing to query: nothing listened on `localhost:9090`.
`scripts/mcp/opsmate.sh` now starts a `kubectl port-forward` to `monitoring/prometheus-prometheus` on
`fawkes-dev-aks` when 9090 is free, and stops it when the server exits. The kube context `mmm4` was renamed
`k3s-lan`; `scripts/session.sh` and its bats test use the new name.

## Verification Strategy

- `prom_query count(up)` through the wrapper returned 64 series, and the port-forward was gone after exit.
- `k8s_get_nodes` through the wrapper listed the 3 AKS nodes.
- `bats tests/bats/unit/test_session.bats` has no failures; `shellcheck scripts/mcp/opsmate.sh` is clean.

## LAN servers

`opsmate-kubernetes-lan` (context `k3s-lan`) and `opsmate-prometheus-lan` (context `k3s-lan`, local port 9091) sit
beside the AKS ones. The wrapper now forwards the local port named by `--url` and reads the cluster from
`PROM_CONTEXT`, so both Prometheus servers can run at once (9090 AKS, 9091 LAN).

## Verification Strategy (LAN servers)

- `prom_query count(up)` via the wrapper: 15 series on `k3s-lan` (port 9091), 64 on AKS (port 9090).
- Both port-forwards are gone after the server exits; shellcheck and shfmt are clean.
