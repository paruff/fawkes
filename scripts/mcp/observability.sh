#!/usr/bin/env bash
# Launch @thotischner/observability-mcp over stdio.
# Uses host npx when node actually runs; otherwise falls back to a node container
# (host node can be missing from Claude Code's PATH or broken by a Homebrew
# dependency bump). Prometheus/Loki come from `kubectl port-forward` on the host;
# containers reach them through host.docker.internal (colima).
set -euo pipefail
PKG="@thotischner/observability-mcp@3.9.22"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
export CONFIG_PATH="${CONFIG_PATH:-${ROOT}/.opencode/observability-mcp.sources.yaml}"
export PATH="/usr/local/bin:/opt/homebrew/bin:/usr/local/opt/node/bin:${PATH}"

if command -v npx > /dev/null && node -v > /dev/null 2>&1; then
  exec npx -y "${PKG}" --stdio
fi

command -v docker > /dev/null || {
  echo "no working node and no docker; cannot start observability MCP" >&2
  exit 127
}
exec docker run -i --rm \
  -v "${ROOT}/.opencode:/cfg:ro" \
  -e CONFIG_PATH=/cfg/observability-mcp.sources.yaml \
  -e "PROMETHEUS_URL=${PROMETHEUS_URL:-http://host.docker.internal:9090}" \
  -e "LOKI_URL=${LOKI_URL:-http://host.docker.internal:3100}" \
  node:22-slim npx -y "${PKG}" --stdio
