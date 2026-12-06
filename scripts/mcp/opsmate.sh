#!/usr/bin/env bash
# Launch an opsmate MCP server (starts the Prometheus port-forward when needed) with a PATH that finds it.
# Claude Code does not put ~/.local/bin on PATH, so a bare `opsmate` command
# in .mcp.json fails with "Connection closed". Usage: opsmate.sh <kubernetes|prometheus|docker> [args...]
set -euo pipefail
export PATH="${HOME}/.local/bin:/usr/local/bin:/opt/homebrew/bin:${PATH}"
# Docker: if colima is the active context, point at its socket so --readonly works
if [ -z "${DOCKER_HOST:-}" ] && [ -S "${HOME}/.colima/default/docker.sock" ]; then
  export DOCKER_HOST="unix://${HOME}/.colima/default/docker.sock"
fi
command -v opsmate > /dev/null || {
  echo "opsmate not found on PATH (${PATH})" >&2
  exit 127
}

# Prometheus: the MCP server needs the in-cluster Prometheus on the local port named by --url (default 9090).
# Start a port-forward when nothing listens there, and stop it when the server exits.
# PROM_CONTEXT/PROM_NAMESPACE/PROM_SERVICE override; use a different --url port per cluster.
prom_port=9090
prev=""
for a in "$@"; do
  [ "$prev" = --url ] && prom_port="${a##*:}"
  prev="$a"
done
if [ "${1:-}" = prometheus ] && ! nc -z localhost "$prom_port" 2> /dev/null; then
  kubectl --context "${PROM_CONTEXT:-fawkes-dev-aks}" -n "${PROM_NAMESPACE:-monitoring}" \
    port-forward "svc/${PROM_SERVICE:-prometheus-prometheus}" "$prom_port:9090" > /dev/null 2>&1 &
  pf=$!
  trap 'kill "$pf" 2> /dev/null || true' EXIT
  for _ in $(seq 1 20); do
    nc -z localhost "$prom_port" 2> /dev/null && break
    sleep 0.5
  done
  opsmate mcp "$@"
  exit $?
fi
exec opsmate mcp "$@"
