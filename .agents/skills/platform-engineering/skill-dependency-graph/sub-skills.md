# skill-dependency-graph: sub-skills

Moved out of `SKILL.md` to keep it short; same content.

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

Example output: [`examples/skill-graph-validation.json`](examples/skill-graph-validation.json)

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

Example output: [`examples/cross-agent-coordination.json`](examples/cross-agent-coordination.json)

### Success Criteria

- Clear orchestration rules
- All failure modes handled
- Parallelization defined
