---
name: skill-dependency-graph
description: "Define and validate the dependency graph between all Fawkes skills to enable intelligent agent orchestration. Use when building skill graphs, validating no circular dependencies, or providing orchestration hints."
license: MIT
compatibility: Claude Code, GitHub Copilot, OpenCode, Cursor, Codex, Gemini CLI
metadata:
  author: paruff
  suite: uFawkesAI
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

```json
{
  "skill": "skill-dependency-graph",
  "status": "valid | invalid",
  "total_skills": 20,
  "edges": 15,
  "cycles": [],
  "topological_order": ["spec", "design", "plan", "build", "test", "review", "release", "deploy"]
}
```

## Success Criteria

- Valid dependency graph
- No cycles
- Clear orchestration order

## Sub-skill: Skill Graph Validation

> **Load trigger:** `"load skill-graph-validation skill"` > **DORA:** Cap 3 (AI-Accessible Internal Data)
> **Token cost:** Low

### Purpose

Ensure the skill dependency graph is valid and acyclic.

### Responsibilities

- Parse all SKILL.md files
- Build dependency graph
- Detect cycles
- Validate ordering

### Inputs

- Skills directory

### Outputs

- `graph-validation.json`

### Validation Rules

- [ ] All skills parsed
- [ ] Dependencies extracted correctly
- [ ] No circular dependencies
- [ ] Topological sort valid
- [ ] All edges valid

### Cycle Detection

```
DFS-based cycle detection:
1. Mark all nodes unvisited
2. For each unvisited node, run DFS
3. If we visit a node already in current DFS stack → cycle
4. Report cycle path
```

### Output Format

```json
{
  "skill": "skill-graph-validation",
  "status": "valid | invalid",
  "nodes": 20,
  "edges": 15,
  "cycles": [],
  "topological_order": ["spec", "design", "plan", "build"],
  "issues": []
}
```

### Success Criteria

- No cycles in dependency graph
- Valid topological ordering

## Sub-skill: Cross-Agent Coordination

> **Load trigger:** `"load cross-agent-coordination skill"` > **DORA:** Cap 3 (AI-Accessible Internal Data)
> **Token cost:** Low

### Purpose

Define how Fawkes agents coordinate across skills.

### Responsibilities

- Define skill ordering
- Define retry rules
- Define escalation rules
- Define parallelization rules

### Inputs

- `skill-graph.json`

### Outputs

- `coordination-rules.json`

### Coordination Rules

#### Ordering

| Rule       | Description                                      |
| ---------- | ------------------------------------------------ |
| Sequential | `spec` → `design` → `plan` (must be ordered)     |
| Parallel   | `test-execution` + `security` (can run together) |
| Gate       | `build-review` requires all prior passing        |

#### Retry

| Failure Type        | Retry | Max Retries | Escalate    |
| ------------------- | ----- | ----------- | ----------- |
| Transient (network) | Yes   | 3           | After 3     |
| Flaky test          | Yes   | 2           | After 2     |
| Policy violation    | No    | 0           | Immediately |
| Security finding    | No    | 0           | Immediately |

#### Escalation

| Level    | Trigger            | Action             |
| -------- | ------------------ | ------------------ |
| Warning  | Non-blocking issue | Log, continue      |
| Block    | Policy violation   | Stop, notify human |
| Critical | Security finding   | Stop, block merge  |

#### Parallelization

| Skills                        | Can Parallelize            |
| ----------------------------- | -------------------------- |
| `test-execution` + `security` | Yes                        |
| `unit-test` + `lint`          | Yes                        |
| `build` + `test-execution`    | No (test depends on build) |

### Output Format

```json
{
  "skill": "cross-agent-coordination",
  "rules": {
    "sequential": [["spec", "design", "plan"]],
    "parallel": [["test-execution", "security"]],
    "gates": ["build-review"]
  },
  "retry": {
    "transient": { "retry": true, "max": 3 },
    "flaky": { "retry": true, "max": 2 },
    "policy": { "retry": false, "escalate": true }
  },
  "escalation": {
    "warning": "log",
    "block": "notify_human",
    "critical": "stop_merge"
  }
}
```

### Success Criteria

- Clear orchestration rules
- All failure modes handled
- Parallelization defined
