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
| `opsmate` | stdio, `opsmate mcp` | the `opsmate` binary on `PATH` |
| `observability` | http, `http://localhost:3000/mcp` | the observability MCP server running locally |

## Why a server shows "failed to connect"

The three http servers send `Authorization: Bearer ${VAR}`. If the variable is not set in the environment
Claude Code was started from, the header is an empty `Bearer`: GitHub answers `400 badly formatted`,
Sentry `401 invalid_token`, context7 "invalid API key". Fix the environment; the servers are not broken.
The VS Code extension does not always inherit your shell, so set the variables where the extension reads them
(for example launch VS Code from a shell that has them, or the `env` block of your user settings), and never
put a token in `.mcp.json`.

For `opsmate` and `observability`, check the binary and the port first (`command -v opsmate`,
`curl -s localhost:3000/mcp`). When they were checked on 2026-12-03 neither was available yet.

## Disabling a server for yourself

Use `/mcp` in an interactive session to disable a server per project. That is local to you and keeps the
shared `.mcp.json` unchanged.

## What an agent does when a server is down

Look for connected tools first (ToolSearch for `opsmate`, `observability`, `github`) and use them for cluster,
metrics and repo questions. If they are not connected, fall back to `kubectl --context <ctx>`, `gh api`,
`promtool` and `curl`, and say that the MCP server was unavailable. Do not guess tool names.
