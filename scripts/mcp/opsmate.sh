#!/usr/bin/env bash
# Launch an opsmate MCP server with a PATH that finds it.
# Claude Code does not put ~/.local/bin on PATH, so a bare `opsmate` command
# in .mcp.json fails with "Connection closed". Usage: opsmate.sh <kubernetes|prometheus> [args...]
set -euo pipefail
export PATH="${HOME}/.local/bin:/usr/local/bin:/opt/homebrew/bin:${PATH}"
command -v opsmate > /dev/null || {
  echo "opsmate not found on PATH (${PATH})" >&2
  exit 127
}
exec opsmate mcp "$@"
