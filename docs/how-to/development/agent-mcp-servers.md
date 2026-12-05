# Configure the MCP servers agents use

`.mcp.json` lists the MCP servers Claude Code can connect to in this repo. This page says what each is,
why some fail, and what to do when one is missing.

## Servers

| Server | Transport | Needs |
| --- | --- | --- |
| `playwright`, `serena` | stdio | nothing |
| `context7` | http | env var `CONTEXT7_API_KEY` |
| `github` | http | env var `GITHUB_TOKEN` |
| `sentry` | http | env var `SENTRY_API_KEY` |
| `opsmate-kubernetes` | stdio, `opsmate mcp kubernetes --readonly` | the `opsmate` binary on `PATH`; kube context `fawkes-dev-aks` |
| `opsmate-prometheus` | stdio, `opsmate mcp prometheus` | `opsmate`, and Prometheus on `localhost:9090` (port-forward below) |
| `opsmate-docker` | stdio, `opsmate mcp docker --readonly` | `opsmate`, and a reachable Docker daemon (`docker version`) |
| `observability` | stdio, `@thotischner/observability-mcp` via `npx` | Prometheus on `localhost:9090`; sources in `.opencode/observability-mcp.sources.yaml` |

Prometheus is reached through a local port-forward, which you start yourself:
`kubectl -n monitoring port-forward svc/prometheus-prometheus 9090:9090`. `opsmate mcp` alone only prints help and
exits (the old `opsmate` entry showed "Connection closed"); it needs a subcommand.

## Why a server shows "failed to connect"

The three http servers send `Authorization: Bearer ${VAR}`. If the variable is not set in the environment
Claude Code was started from, the header is an empty `Bearer`: GitHub answers `400 badly formatted`,
Sentry `401 invalid_token`, context7 "invalid API key". Fix the environment; the servers are not broken.
The VS Code extension does not always inherit your shell, so set the variables where the extension reads them
(for example launch VS Code from a shell that has them, or the `env` block of your user settings), and never
put a token in `.mcp.json`.

For the opsmate and observability servers, check the binary (`command -v opsmate`) and the port-forward
(`curl -s localhost:9090/-/ready`) first.

## Disabling a server for yourself

Use `/mcp` in an interactive session to disable a server per project. That is local to you and keeps the
shared `.mcp.json` unchanged.

## What an agent does when a server is down

Look for connected tools first (ToolSearch for `opsmate`, `observability`, `github`) and use them for cluster,
metrics and repo questions. If they are not connected, fall back to `kubectl --context <ctx>`, `gh api`,
`promtool` and `curl`, and say that the MCP server was unavailable. Do not guess tool names.
