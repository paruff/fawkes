# Lean Planning System — Fawkes

> **Purpose:** Document the collapsed 3-artifact planning system: **Suite Vision → Repo PRD → Feature Plans → suite board**.
> Replaces 7 scattered docs with 3 horizons + 1 execution surface.

**Status:** Living document — update when conventions drift. **Owner:** @paruff

---

## 1. The Three Horizons (Collapsed)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ YEARS/MONTHS  │ uFawkes.dev/VISION.md + suite-release plan (Phase 0–6)     │
│               │   Suite north star, principles, phase gates, 10 repos      │
├─────────────────────────────────────────────────────────────────────────────┤
│ WEEKS         │ fawkes/docs/prd/active.md  (30-day rolling PRD)            │
│               │   This repo's intent, traces to suite phase + plane reqs   │
├─────────────────────────────────────────────────────────────────────────────┤
│ FEATURE       │ fawkes/docs/ai-sdlc/<feature>/intent.md → spec.md → plan.md│
│               │   Each traces to PRD goal + suite plane requirement        │
└─────────────────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ TODAY/EXECUTE │ suite board (GitHub Projects)                                │
│               │   Single source of truth for STATUS + ROUTING              │
│               │   Labels = WHO does work (goal, claude-code, opencode)     │
└─────────────────────────────────────────────────────────────────────────────┘
```

**Governance rule:** When documents disagree, **lower horizon wins** (closer to execution). The PRD is the single source of truth for this repo's weekly priorities. suite board is the rendered view — never edited by hand for scope changes.

---

## 2. Horizon Responsibilities

| Horizon | Document | Owner | Cadence | Audience |
|---|---|---|---|---|
| **Years/Months** | `uFawkes.dev/VISION.md` + `suite-release/plan.md` | @paruff | Annual / per phase gate | All stakeholders |
| **Weeks** | `fawkes/docs/prd/active.md` | @paruff | Weekly (session start) | Agents, Maintainer |
| **Feature** | `fawkes/docs/ai-sdlc/<feature>/` | Feature lead | Per feature lifecycle | Implementation team |
| **Today** | suite board queries | Agent | Session start | Agent doing the work |

---

## 3. Traceability Chain (Mandatory)

Every artifact **must** trace upward explicitly:

| Artifact | Must Reference (in header) |
|---|---|
| `uFawkes.dev/VISION.md` | — (root) |
| `suite-release/plan.md` | `VISION.md` phase gates |
| `fawkes/docs/prd/active.md` | `VISION.md` → `suite-release` Phase N (Release Name) |
| `docs/ai-sdlc/<feature>/intent.md` | `prd/active.md` goal + `suite-release` plane |
| `docs/ai-sdlc/<feature>/spec.md` | `intent.md` + acceptance criteria |
| `docs/ai-sdlc/<feature>/plan.md` | `spec.md` + PRD goal mapping |
| suite board goal issue | `plan.md` Goals table row |

**Example — `docs/prd/active.md` header:**
```markdown
**Traces to:** uFawkes.dev/VISION.md → suite-release plan Phase 6 (fawkes Alpha)
```

**Example — `docs/ai-sdlc/client-scale-delivery/intent.md` header:**
```markdown
**Traces to:** `docs/prd/active.md` Goal 1 (Beta delivery) → suite-release Phase 6
```

---

## 4. Artifact Templates

### 4.1 Repo PRD — `docs/prd/active.md` (30-Day Rolling)

```markdown
# PRD: Fawkes — <Current Focus>

**Traces to:** uFawkes.dev/VISION.md → suite-release plan Phase <N> (<Release>)
**Status:** Active | **Owner:** @paruff | **Horizon:** 30 days

## Problem
<What cannot be done today, who is affected>

## Goals (Next 30 Days)

1. <Measurable goal with evidence type> → maps to suite board goal issue
2. <Measurable goal with evidence type>

## Non-Goals (Explicit)
<Out of scope for this cycle — reference VISION.md non-goals if relevant>

## Users & Success Evidence
| User | Primary Need | Evidence of Success |
|---|---|---|

## Functional Requirements (Session-Level)
FR-1 — <Requirement with done-state + evidence sentence>
FR-2 — ...

## Success Metrics (DORA-First)
| Metric | Definition | Baseline | 30-Day Target |
|---|---|---|---|

## Today's Outcome (Updated Each Session)
**Done-state:** <One sentence: what observable behavior proves today's goal is achieved>
**Evidence:** <Command output / CI run / ArgoCD sync / Grafana screenshot that proves it>

## Learning Log (Append Each Session)
- **Plan gate:** <observation or "deferred: reason">
- **Execute gate:** <observation or "deferred: reason">
- **Verify gate:** <observation or "deferred: reason">
```

**Approval:** Owner reviews PRD at cycle start. Updates "Today's Outcome" at each session start.

---

### 4.2 Feature Intent — `docs/ai-sdlc/<feature>/intent.md`

```markdown
# Intent: <Feature Name>

**Traces to:** `docs/prd/active.md` Goal <N> → suite-release Phase <N> | **Epic:** #<issue> | **Spec:** [`spec.md`](spec.md)

## Problem
<What cannot be done today, who is affected, pain points>

## Proposed Outcome
<Measurable outcome — links to PRD goal evidence>

## Affected Users and Systems
<Teams, services, components, external dependencies>

## Constraints
<Hard limits: security, compliance, budget, timeline, tech debt>

## Non-Goals
<Explicitly out of scope — prevents scope creep>

## Open Questions
<Decisions needed before spec can be written>
```

**Approval gate:** Owner reviews `intent.md` before spec starts.

---

### 4.3 Feature Spec — `docs/ai-sdlc/<feature>/spec.md`

```markdown
# Spec: <Feature Name>

**Traces to:** [`intent.md`](intent.md) | **Plan:** [`plan.md`](plan.md) | **PRD Goal:** <N>

## Decisions (owner, <date>)

| ID | Question | Answer |
|---|---|---|
| D1 | <Key decision> | <Rationale + owner> |

## Acceptance Criteria

- **AC-<FEATURE>-01** <Measurable criterion with evidence type>
- **AC-<FEATURE>-02** <Measurable criterion with evidence type>

## Design

<Architecture, data flow, interfaces. Reference suite plane requirements for this phase.>

## Interfaces

<Contracts — link to `docs/API_SURFACE.md`>

## Design Tokens / Visual Standards

<Reference `DESIGN.md` and suite tokens — deviations proposed upstream>

## Pipeline Invariants

<Deviations from suite PI-1 through PI-5>
```

**Approval gate:** Owner + technical lead review `spec.md` before plan starts.

---

### 4.4 Feature Plan — `docs/ai-sdlc/<feature>/plan.md`

```markdown
# Plan: <Feature Name>

**Traces to:** [`spec.md`](spec.md) → [`intent.md`](intent.md) | **Epic:** #<issue>
| **Status:** suite board | **PRD Goal:** G<N>

<One-line summary: what this delivers, timeline, priority>

## Goals (→ suite board Goal Issues)

| # | Goal | Issue | Criteria | Route | Priority |
|---|---|---|---|---|---|
| 1 | <Goal description> | #<n> | AC-<X>-01 | `claude-code` / `opencode,model:<model>` | P0 |

## Sequence

```text
week        1          2          3          4
G1 <name>   ██████████
G2 <name>              ████████████
```

| Goal | Depends on | Why |
|---|---|---|
| G2 | G1 | <Dependency rationale> |

## Risks

| Risk | Mitigation |
|---|---|
| <Risk> | <Concrete mitigation> |

## Verification Strategy

| Criterion | Evidence | How |
|---|---|---|
| AC-<X>-01 | <CI run / ArgoCD sync / Grafana screenshot / test output> | <Command or link> |

## Harnesses and Models

| Work | Harness and Model | Label |
|---|---|---|
| `goal` issues, specs, ADRs, security, `infra/` | Claude Code, Opus/Sonnet | `goal,claude-code` |
| Multi-file, well-specified | opencode, Nemotron 3 Ultra | `opencode,model:nemotron-3-ultra` |
| Single-file, mechanical | opencode, GLM-5.3 Flash | `opencode,model:glm-5.3-flash` |

**Rules:** Security/RBAC/secrets/`infra/` → always `goal` + Claude Code. Free-tier models never get security work.

## Exit Criteria

- [ ] <Issue> closed with AC-<X>-01 to AC-<X>-NN each linking evidence
- [ ] <Epic issue> closed
```

**Approval gate:** Owner reviews `plan.md` before implementation starts.

---

## 5. suite board Integration — Automated gh CLI

### 5.1 Board Configuration

suite board fields (created by `scripts/setup-suite-board.sh`):

| Field | Type | Values |
|---|---|---|
| Status | Single select | Backlog, Ready for agent, In Progress, Needs human, Blocked, Done |
| Priority | Single select | P0, P1, P2, P3 |
| Gate | Single select | intent, spec, plan, PR review, merge/release |
| Release | Single select | Suite hygiene, AI 2.0, Dojo 0.2, Obs 1.0, Pipe 2.0, DevX stable, fawkes Alpha |
| Routing | Labels | `goal`, `claude-code`, `opencode`, `model:*` |

### 5.2 Sync Direction: PRD → Board (Never Board → PRD)

```bash
# 1. Create goal issue from plan.md row
gh issue create --repo paruff/fawkes \
  --title "Goal: <Goal description>" \
  --body "**Traces to:** \`docs/ai-sdlc/<feature>/plan.md\` row G<n>

## Acceptance Criteria
- AC-<FEATURE>-<n> <criterion>

## Exit Criteria
- <Specific verification command/output>

## Route
<label from plan.md Harnesses table>" \
  --label "goal,<routing-label>" \
  --project "uFawkes Suite Release" --project-field "Release=fawkes Alpha" --project-field "Priority=P0"
```

### 5.3 Agent Workflow Commands

```bash
# Start work — claim item
gh project item-edit 1 --owner uFawkes --url <issue-url> --field Status --value "In Progress"
git checkout -b <feature>-<issue-number>

# PR ready — move to review
gh project item-edit 1 --owner uFawkes --url <issue-url> \
  --field Status --value "Needs human" --field Gate --value "PR review"

# Blocked
gh project item-edit 1 --owner uFawkes --url <issue-url> --field Status --value "Blocked"
gh issue edit <issue-url> --add-body "Blocked by: <reason>"
```

### 5.4 Daily Queries (Standup)

```bash
# Next claimable item for my routing label
LABEL="${ROUTING_LABEL:-opencode}"
gh project item-list 1 --owner uFawkes --limit 300 \
  --query "status:\"Ready for agent\" is:open label:$LABEL" \
  --format json --jq '.items | sort_by(.priority // "P9", .content.number) | .[:1][] | "\(.content.repository)#\(.content.number) \(.title)"'

# Items waiting on me
gh project item-list 1 --owner uFawkes --limit 300 \
  --query 'status:"Needs human" is:open assignee:@me' \
  --format json --jq '.items[] | "\(.gate // "-")\t\(.content.repository)#\(.content.number) \(.title)"'
```

### 5.5 Automation Script: `scripts/board-sync.sh`

```bash
#!/usr/bin/env bash
# scripts/board-sync.sh — suite board automation
set -euo pipefail

ACTION="${1:-}"
ISSUE_URL="${2:-}"

case "$ACTION" in
  claim)
    gh project item-edit 1 --owner uFawkes --url "$ISSUE_URL" --field Status --value "In Progress"
    ;;
  pr-ready)
    gh project item-edit 1 --owner uFawkes --url "$ISSUE_URL" \
      --field Status --value "Needs human" --field Gate --value "PR review"
    ;;
  blocked)
    REASON="${3:-blocked}"
    gh project item-edit 1 --owner uFawkes --url "$ISSUE_URL" --field Status --value "Blocked"
    gh issue edit "$ISSUE_URL" --add-body "Blocked by: $REASON"
    ;;
  next)
    LABEL="${ROUTING_LABEL:-opencode}"
    gh project item-list 1 --owner uFawkes --limit 300 \
      --query "status:\"Ready for agent\" is:open label:$LABEL" \
      --format json --jq '.items | sort_by(.priority // "P9", .content.number) | .[:1][] | "\(.content.repository)#\(.content.number) \(.title)"'
    ;;
  create-goal)
    # Usage: board-sync.sh create-goal "Goal title" "plan.md row" "AC" "route" "priority"
    TITLE="$2"; ROW="$3"; AC="$4"; ROUTE="$5"; PRI="${6:-P0}"
    gh issue create --repo paruff/fawkes --title "Goal: $TITLE" \
      --body "**Traces to:** \`$ROW\`\n\n## Acceptance Criteria\n- $AC\n\n## Route\n$ROUTE" \
      --label "goal,$ROUTE" --project "uFawkes Suite Release" --project-field "Release=fawkes Alpha" --project-field "Priority=$PRI"
    ;;
  *)
    echo "Usage: board-sync.sh {claim|pr-ready|blocked|next|create-goal} <args>"
    exit 1
    ;;
esac
```

---

## 6. Agent Workflow — End to End

```mermaid
flowchart TD
    A[Owner: Update PRD Today's Outcome] --> B[Agent: Read PRD + Feature Plan]
    B --> C{Feature exists?}
    C -->|No| D[Brainstorm → intent.md → spec.md → plan.md]
    C -->|Yes| E[Read plan.md Goals table]
    D --> F[Owner approves each gate]
    F --> G[Create suite board goal issues from plan.md]
    E --> G
    G --> H[Agent claims: board-sync.sh claim <url>]
    H --> I[Implement with TDD + Superpowers skills]
    I --> J[PR opens → board-sync.sh pr-ready]
    J --> K[Owner reviews → merges]
    K --> L[Board auto-sets Done via "Closes owner/repo#N"]
    L --> M[Session end: append to PRD Learning Log]
    M --> A
```

---

## 7. Superpowers Skills Integration

| Stage | Skill | Purpose |
|---|---|---|
| **Brainstorm** | `brainstorming` | Classify (spike/bounded/architectural), explore approaches, write design |
| **Spec** | `brainstorming` (architectural) | Produce written `spec.md` with self-review |
| **Plan** | `writing-plans` | Convert approved spec → task-level `plan.md` with TDD steps |
| **Execute** | `subagent-driven-development` or `executing-plans` | Implement plan task-by-task with verification |
| **Verify** | `verify-before-done` | Run tests, lint, confirm evidence before claiming done |

**Critical:** Always invoke `brainstorming` before creative work. Always invoke `writing-plans` after spec approval.

---

## 8. Conventions & Guardrails

### 8.1 Artifact Chain Enforcement (CI Gate)

```bash
# .github/workflows/artifact-chain.yml — runs on every PR
bash scripts/check-artifact-chain.sh HEAD HEAD
# Fails if: spec without intent, plan without spec, code change in protected paths without plan
```

### 8.2 Status Discipline

| Anti-pattern | Correct |
|---|---|
| ✅ in plan.md | Status ONLY on suite board |
| Status labels on issues | suite board Status field |
| "Done" without evidence | Every exit criterion links CI run / sync / screenshot |
| Board edited by hand for scope | PRD is edited; board synced from PRD |

### 8.3 Sizing Rules

- **One PR ≤ 400 lines** (CI blocks — needs `large-pr-approved`)
- **One issue < 2 days agent work** (lead time target)
- **Plan tasks** = independently testable deliverables

---

## 9. Drift Detection & Correction

### 9.1 Upward Feedback (Automated via PRD Learning Log)

```
Session end → PRD Learning Log (3 lines: plan/execute/verify)
       │
       ▼ (next session start)
Owner reads prior log → acts on or explicitly defers
       │
       ▼ (weekly)
Weekly read of last 5 entries → exactly 1 process change
```

**Rule:** The PRD Learning Log is the **only** formal upward feedback path. No silent corrections.

### 9.2 Weekly Audit (Scriptable)

```bash
# scripts/weekly-audit.sh
# 1. PRD Goals ↔ suite board goal issues (count, priority, status)
# 2. Feature plan Goals ↔ suite board sub-issues
# 3. MILESTONES deliverables ↔ PLATFORM_STATUS.md (machine reality)
# 4. Flag: items in plan not on board, on board not in plan, priority mismatches
```

### 9.3 Suite Plan Reality Check

`uFawkes.dev` suite plan's "Next steps" section is the cross-repo source of truth. `fawkes` PRD must align with its current Phase.

---

## 10. Stakeholder Views

| Stakeholder | Primary Doc | What They See |
|---|---|---|
| **Product Owner** | `uFawkes.dev/VISION.md`, `suite-release/plan.md` | Suite north star, phase gates |
| **Platform Engineer** | `docs/prd/active.md` | 30-day goals, today's outcome |
| **Agent (Claude Code)** | `docs/prd/active.md` + feature `plan.md` | Today's task, verification commands |
| **Agent (opencode)** | suite board "Ready for agent" query | Next claimable item with files, criteria |
| **Dojo Curriculum** | `suite-release/plan.md` plane reqs | What planes verified for each belt |
| **Security/Audit** | `VISION.md` Principle 3 + plane Security | Non-negotiables, evidence-linked criteria |

---

## 11. Archived Documents (Do Not Use)

| Document | Replaced By | Archive Location |
|---|---|---|
| `VISION.md` (fawkes) | `uFawkes.dev/VISION.md` | `docs/archive/VISION.md` |
| `MILESTONES.md` | PRD + suite plan | `docs/archive/MILESTONES.md` |
| `EXECUTION_QUEUE.md` | PRD Goals + suite board | `docs/archive/EXECUTION_QUEUE.md` |
| `plan-for-the-day.md` | PRD "Today's Outcome" | `docs/archive/plan-for-the-day.md` |

**Migration:** Move to `docs/archive/` with a header noting replacement. Update any remaining references.

---

## 12. Reference: Current Active Feature (Week of 2026-12-05)

| Feature | Intent | Spec | Plan | Epic | PRD Goal | Status |
|---|---|---|---|---|---|---|
| client-scale-delivery | ✅ | ✅ | ✅ | #1805 | G1 (Beta delivery) | **Active** |
| tracer-bullet-alpha | ✅ | ✅ | ✅ | #1804 | G0 (Alpha gate) | Blocked on #1797 |
| openbao-secrets | ✅ | ❌ | ✅ | #2380 | G1 prerequisite | In Progress |
| gateway-api | ✅ | ❌ | ✅ | #2376 | G1 prerequisite | Planning |
| artifact-chain | ✅ | ❌ | ✅ | #2174 | G1 prerequisite | In Progress |

> **Drift indicator:** Missing `spec.md` = drift. See `artifact-chain/intent.md` for enforcement plan.

---

## 13. Related Documents

| Document | Purpose |
|---|---|
| `uFawkes.dev/VISION.md` | Suite north star, principles, phase gates |
| `uFawkes.dev/docs/ai-sdlc/suite-release/plan.md` | Phase 0–6 cross-repo release plan |
| `docs/prd/active.md` | **This repo's 30-day PRD (canonical intent)** |
| `docs/ai-sdlc/<feature>/` | Feature intent→spec→plan |
| `suite board` | Status + routing (execution surface) |
| `docs/BACKLOG.md` | Full triaged issue pool (value/effort scored) |
| `PLATFORM_STATUS.md` | Machine-generated live verification |
| `AGENTS.md` §14 | Board workflow, gh commands |
| `docs/ai-sdlc/README.md` | uFawkesAI template for intent→spec→plan |
| `docs/PROMPT_LIBRARY.md` | Tested prompts for repeating tasks |
| Superpowers `brainstorming` | Design exploration + spec writing |
| Superpowers `writing-plans` | Plan generation from approved spec |

---

## 14. Change Log

| Date | Change | Author |
|---|---|---|
| 2026-12-05 | Collapsed to 3-artifact system; archived 4 docs | @paruff |

---

*This document is the single source of truth for Fawkes's planning conventions. When in doubt: read `AGENTS.md` §14, the suite release plan's "The board: statuses, gates and moves," and each artifact's "Traces to" header.*
