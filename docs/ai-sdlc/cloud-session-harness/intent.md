# Intent: the local gates run in Claude Code cloud sessions

**Who:** the owner, and any collaborator or agent who works on this repo from a Claude Code cloud
session (claude.ai/code, `CLAUDE_CODE_REMOTE=true`) instead of a set-up laptop.

**Job:** get the same shift-left checks, guard hooks and working instructions in a cloud session
as in a local clone, or be told plainly which ones are missing.

**Why now:** an audit of a fresh cloud session on 2026-12-23 found that the SessionStart doctor
and the Stop gate both fail without telling the agent, that no git hook is installed, and that
one MCP server runs shell commands the guard hooks never see. A cloud session can therefore push
commits no local gate has checked, and CI is the first signal. That is the gap
[`detect-missing-hooks`](../detect-missing-hooks/plan.md) set out to make visible.

**Goals:**

- a cloud session starts with `pre-commit`, the git hooks and the hook tools in place;
- when a gate cannot run, the agent is told at session start;
- every tool that can run a shell command or write a file goes through the guard hooks, or is off;
- `AGENTS.md` does not prescribe a step that cannot work in a cloud session.

**Non-goals:** new gates, new MCP servers, new skills, any change to what the gates enforce, any
change to local or OpenCode sessions beyond the shared Serena setting, cluster tools (`kubectl`,
`helm`, `terraform`) in the cloud container.

**Anti-goals:** a gate made quieter instead of made to run; a setup step each session repeats by
hand; a wider allowlist.

**Traces to:** no issue or milestone yet. This is a collaborator's proposal from a harness audit;
the owner decides which parts to accept ([`spec.md`](spec.md), Decisions) and opens the issues.
Earlier work of the same kind: [`harness-retro-fixes`](../harness-retro-fixes/plan.md).
