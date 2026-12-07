---
name: skill-dependency-graph
description: Validate Fawkes skill ordering and dependencies, detect cycles and coordinate skills across agents
license: MIT
compatibility: Claude Code, GitHub Copilot, OpenCode, Cursor, Codex, Gemini CLI
metadata:
  author: paruff
  suite: uFawkesAI
when_to_use:
- validating skill ordering or dependencies
- checking for dependency cycles between skills
when_not_to_use:
- adding a new skill (use skill-creator)
inputs:
  skill_graph:
    type: path
    description: skill-graph.json
outputs:
  graph_validation:
    type: json
    description: skill-graph-validation.json
escalation: If the input is missing or ambiguous, stop and ask instead of guessing

---

# Skill: Skill Dependency Graph & Cross-Agent Coordination

> **Load trigger:** `"load skill-dependency-graph skill"` > **DORA:** Cap 3 (AI-Accessible Internal Data)
> **Token cost:** Low

## Purpose

Define and validate the dependency graph between all Fawkes skills to enable intelligent agent orchestration.

## Responsibilities

- Build skill dependency graph
- Validate no circular dependencies
- Validate required skill ordering
- Provide orchestration hints to agents

## Inputs

- Skills directory
- Skill manifests

## Outputs

- `skill-graph.json`
- `orchestration-hints.json`

## Skill Order (Fawkes Lifecycle)

```
spec → design → plan → build → test → security → build-review → release → deploy
```

## Dependencies

| Skill                 | Depends On                            |
| --------------------- | ------------------------------------- |
| `design`              | `spec`                                |
| `plan`                | `spec`, `design`                      |
| `build`               | `plan`, `design`                      |
| `test-execution`      | `build`                               |
| `security`            | `build`                               |
| `build-review`        | `build`, `test-execution`, `security` |
| `release-engineering` | `build-review`                        |
| `cd`                  | `release-engineering`                 |

## Validation Rules

- [ ] Graph built from all skills
- [ ] No circular dependencies
- [ ] Ordering valid
- [ ] Orchestration hints generated

## Output Format

Example output: [`examples/skill-dependency-graph.json`](examples/skill-dependency-graph.json)

## Success Criteria

- Valid dependency graph
- No cycles
- Clear orchestration order

## Process

1. Load the skill graph and the Skill Order.
2. Validate dependencies and detect cycles (see sub-skills.md).
3. Write the validation report.

## Sub-skills

[`sub-skills.md`](sub-skills.md) holds: Skill Graph Validation, Cross-Agent Coordination. Load it when the task names one of them.
