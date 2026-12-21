# Plan: agents and commands with frontmatter boundaries that guide the process

**Traces to:** #3182 (milestone: Continuous improvement) | **Roadmap:**
[`../release-roadmap/plan.md`](../release-roadmap/plan.md) | **Status:** Approved by the owner
2026-12-16, including touching more than five files across the batches below.

Repo facts were checked against `main` at `c0ec6c27` on 2026-12-16. The OpenCode behaviour
below was observed with OpenCode v2.5.1 (`opencode debug agents --standalone`) in a
throwaway project. The Claude Code behaviour comes from its docs (sub-agents, skills and
permissions pages) and was not run.

## What the repo has today

| # | Finding | Effect |
| --- | --- | --- |
| F1 | `.agents/agents/` holds `planner`, `builder`, `verifier`, `operator`, each with only `name`, `description` and `mode: all`. Their boundaries are prose in the body | No harness enforces any of them |
| F2 | Neither `.claude/agents` nor `.opencode/agents` exists, so **neither Claude Code nor OpenCode loads these agents** | The four agents are documentation, not agents |
| F3 | `scripts/check-agents.sh` reports PASS anyway: it skips the mount check whenever the mount is `.opencode/agents`, which is always | A false pass. Nothing runs it (not in pre-commit, `Makefile` or CI) |
| F4 | `scripts/check-harness-parity.sh` fails today on an MCP server-set difference between `opencode.json` and `.mcp.json`. Nothing runs it either | Out of scope here; noted for a separate issue |
| F5 | `.agents/commands/` holds nine tool commands with `description` and `agent: fast\|medium`. None guides intent → spec → plan → build → verify → review → ship. `promtool-test.md` hardcodes `/Users/philruff/...` | No process commands; a hardcoded path breaks `AGENTS.md` §7 |
| F6 | `operator.md` names `/release` and `/measure`, which don't exist. `verifier.md` names `.agents/assertions/cross-validation-runner.sh`, which doesn't exist | The bodies promise things the repo doesn't have |

## What the two harnesses accept

| Field | Claude Code (`.claude/agents/`) | OpenCode v2 (`.opencode/agents/`) |
| --- | --- | --- |
| `name`, `description` | Required | `description` used; `name` overrides the file name |
| `tools`, `disallowedTools`, `skills`, `hooks` | Read | Ignored, one WARN line in the log (observed) |
| `mode` | Ignored | `primary`, `subagent` or `all` |
| `permissions` (action, resource, effect) | Ignored | Read; `edit` rules with path globs are applied (observed: `edit * deny`, `edit services/** allow`) |
| `model` | `sonnet`, `opus`, `haiku`, `fable`, full ID or `inherit` | Must be `provider/model`. **`model: opus` makes OpenCode skip the whole agent** with only a WARN (observed) |
| Unknown keys (e.g. `fawkes`) | Ignored silently | Ignored, one WARN line (observed) |
| Commands | `description`, `argument-hint`, `allowed-tools`, `context: fork` plus `agent` runs as a subagent | `description`, `agent`, `subagent`; `model` has the same format clash |

## Approach

**One file per agent, mounted into both harnesses**, the way skills and commands already are:
`.claude/agents -> ../.agents/agents` and `.opencode/agents -> ../.agents/agents`. Each file
carries the fields both harnesses read, plus one `fawkes:` block that holds the contract.
A linter checks that the harness fields agree with the contract.

Rejected: generating separate per-harness files from a neutral schema. It avoids OpenCode's
one WARN line, but adds a build step and generated files to keep in sync, for no difference
in behaviour.

```yaml
---
name: builder
description: "…"
# Claude Code
tools: Read, Grep, Glob, Edit, Write, Bash, Skill
skills: [lang-python, kubernetes-manifests, terraform-modules, github-actions, pre-commit-local]
# OpenCode
mode: subagent
permissions:
  - {action: edit, resource: "*", effect: deny}
  - {action: edit, resource: "services/**", effect: allow}
# Fawkes contract, checked by scripts/check-agent-boundaries.py
fawkes:
  writes: ["services/**", "tests/**", "platform/**", …]
  hands_off_to: verifier
  model_tier: implementation      # planning | implementation | review | operations
  never: [merge, push-main, tag]
---
```

Rules the linter enforces:

- No `model` key in any agent or command file (it breaks OpenCode). The tier lives in
  `fawkes.model_tier`; the routing table in uFawkesAI maps tiers to models.
- `fawkes.writes` equals the set of `edit … allow` resources in `permissions`, and
  `permissions` starts with `edit * deny`. An agent that writes nothing has `writes: []`
  and no `Edit` or `Write` in `tools`.
- `fawkes.hands_off_to` names an agent that exists. `skills` entries exist under
  `.agents/skills/`.
- Both mounts are symlinks that resolve to `.agents/agents` (fixes F3).
- Commands: `description` required; `agent`, when set, names a repo agent or one of the
  suite agents (`fast`, `medium`) from uFawkesAI; no `model`; no absolute paths (F5).

Claude Code has no frontmatter field for write paths. Batch 4 enforces `fawkes.writes` for
Claude Code with a `PreToolUse` hook on `Edit` and `Write`, declared in each agent's `hooks`.

### Process commands

One command per step, under `.agents/commands/sdlc/` so the names can't collide with
built-ins (`review` is reserved in OpenCode; Claude Code has its own `/code-review`). Claude
Code runs them as `/sdlc:<step>`, OpenCode as `/sdlc/<step>`.

| Command | Agent | Produces |
| --- | --- | --- |
| `sdlc/intent` | planner | `docs/ai-sdlc/<feature>/intent.md` |
| `sdlc/spec` | planner | `spec.md` with binary acceptance criteria |
| `sdlc/plan` | planner | `plan.md` with a Verification Strategy |
| `sdlc/build` | builder | Failing tests, then the code |
| `sdlc/verify` | verifier | A verdict with evidence |
| `sdlc/review` | verifier | A review per `REVIEW.md` |
| `sdlc/ship` | operator | Commit, push, draft PR; never merge |

Each uses `context: fork` plus `agent` (Claude Code) and `agent` (OpenCode).

## Batches

Each batch is one PR under 400 lines, opened against `main`.

| Batch | Delivers | Test first |
| --- | --- | --- |
| 1 (in review) | This plan (#3187, merged); `scripts/check-agent-boundaries.py` with 22 unit tests on fixtures. Run on the repo it reports 16 problems, which batches 2 and 3 fix | 18 of the 22 tests failed against an empty stub before the checker existed; the other 4 are the "valid input passes" cases |
| 2 (in review) | The four agents get boundary frontmatter; both mounts as symlinks; bodies stop promising missing files (F6); `scripts/check-agents.sh` removed, its checks now in the new checker. Evidence: `opencode debug agents` lists all four with their `edit` rules, and a headless Claude Code run lists `builder`, `operator`, `planner`, `verifier` among its subagents. The checker drops from 16 problems to the 10 that batch 3 fixes | A test that the repo's own agents and mounts pass failed with 6 errors before this batch (2 mounts, 4 missing `fawkes` blocks) |
| 3 (in review) | Seven `sdlc/` process commands, each forked onto its agent; three hardcoded home paths replaced with `git rev-parse --show-toplevel` (F5). The checker now also requires each step's agent and `context: fork`. Evidence: a headless Claude Code run lists `sdlc:intent`, `spec`, `plan`, `build`, `verify`, `review`, `ship`; `check-agent-boundaries.py` exits 0 on the repo. Not verified: how OpenCode treats `context: fork` and `argument-hint` (its command list came back empty in a standalone server, so I couldn't observe it) | `test_the_whole_repo_passes` failed with the 10 problems; the two new rule tests failed against the old tuple of steps |
| 4 (in review) | `scripts/hooks/agent-write-scope.py`, declared by each agent as its own `PreToolUse` hook on `Edit\|Write`; the checker requires it; the checker runs in pre-commit (`agent-boundaries`, `.shift-left.yml` says CI covers it through `pytest tests/unit/`). Evidence from headless Claude Code runs as `planner`: a write to `docs/ai-sdlc/_hook_probe/ok.txt` was created; a write to `services/_hook_probe.txt` was blocked with the guard's message, even with `--permission-mode acceptEdits`. Both probes cleaned up | 23 guard tests failed before the script existed; 3 checker tests failed before the rule existed; the two real-repo tests failed until the four agents declared the hook |
| 5 (draft PR) | Optional `fawkes.denies` in the write-scope hook (a deny beats an allow), and `builder` denies the Argo CD `Application`, `ApplicationSet` and `AppProject` paths its `platform/**` allow covered (AGENTS.md §6 needs the owner's approval for those). Evidence: all 63 such manifests under `platform/` are denied for `builder` | 9 of the 9 new tests in `tests/unit/test_agent_write_scope.py` failed before the hook read `denies` |

## Verification Strategy

- `uv run --python 3.14 --no-project --with pytest --with pyyaml python -m pytest -q tests/unit/test_agent_boundaries_check.py`
  passes, and each rule has a fixture that fails it.
- `python3 scripts/check-agent-boundaries.py` exits 0 on the repo after Batch 3, and 1 before.
- `opencode debug agents --standalone` lists `planner`, `builder`, `verifier` and `operator`,
  with the `edit` rules from each file. That's evidence for Batch 2, pasted in the PR.
- In Claude Code, `/agents` lists the four agents after Batch 2. A screenshot or transcript
  goes in the PR.

## Not in scope

- The MCP server-set drift (F4): a separate issue.
- Changes to skills (#2741, #2748).
- `.github/workflows/`: Batch 4 uses pre-commit only. A CI job, if wanted, is part of #3183.
