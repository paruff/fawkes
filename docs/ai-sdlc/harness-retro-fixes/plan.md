# Plan: harness retrospective fixes

**Traces to:** [`intent.md`](intent.md)

## Changes

| Batch | What |
| ----- | ---- |
| 1 | `scripts/shift-left.sh` and `scripts/preflight.sh` put `.venv/bin` (and `~/.local/bin` for shift-left) on PATH, so the doctor, `require-tool` and pytest find what the checkout installed |
| 2 | `scripts/on-cluster.sh <aks\|lan> [--namespace ns] -- cmd`: runs `cmd` with `KUBECONFIG` set to a private copy of one context; refuses if the context is missing, the copy is empty or names another cluster |
| 3 | `.claude/settings.json` gains a `permissions.allow` list of read-only command prefixes (kubectl get/describe/logs, gh view/list/checks, helm list/history/status, git status/log/diff, `make preflight`); hooks unchanged |
| 4 | `.agents/commands/after-merge.md`: confirm the merge, fast-forward `main`, run preflight, report |
| 5 | `AGENTS.md` §9: code PRs edit the feature's existing plan batch row (maintainer-approved by the owner's request) |

Not in the repo: the zsh rules were added to the owner's local memory.

## Verification Strategy

- `bats tests/bats/unit/test_tool_path.bats`: a stubbed `pre-commit` in `.venv/bin` and `mkdocs` in
  `~/.local/bin` are found with a bare PATH; preflight finds `pytest` in `.venv/bin`.
- `bats tests/bats/unit/test_on_cluster.bats` (kubectl stubbed): the command sees only the chosen
  context; unknown cluster, missing context, empty extract and a wrong-cluster extract all refuse
  and run nothing; the copy is mode 600, removed afterwards; exit codes pass through.
- `pytest tests/unit/test_claude_settings_permissions.py`: every allowed rule is a plain `Bash(prefix:*)`
  rule, none can write, none allows a shell or interpreter, hooks are kept.
- `bats tests/bats/unit/test_preflight.bats` still passes.
- By hand: a new session's SessionStart no longer prints `FAIL D3`.
