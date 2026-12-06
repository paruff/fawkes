# ARCHIVED: Fawkes — Plan for the Day

> **Archived:** 2026-12-05 | **Replaced by:** `fawkes/docs/prd/active.md` "Today's Outcome" + `scripts/board-sync.sh next`

---

This document previously set the daily goal, TDD protocol, and retrospective. The **PRD "Today's Outcome"** (done-state + evidence sentence) now serves this at session start. The **Learning Log** in the PRD replaces the retrospective. **Project #7 queries** replace the daily issue list.

**Do not update this file.** Update the PRD at session start/end instead.

---

## Original Content (Preserved for Reference)

### Primary Goal (Example)

Finish Azure AKS cutover: terraform apply, verify kubectl context, bootstrap ArgoCD.

### TDD Execution Protocol

1. State goal as verifiable check
2. Run and confirm starting state
3. Minimum change to pass
4. Re-run and link evidence

### Retrospective Sections

- What actually got done
- What surprised us (feeds EXECUTION_QUEUE.md)
- Backlog deltas
- Carry over to tomorrow

### How This Connects

| Tier | File |
|---|---|
| ↑ Weeks | EXECUTION_QUEUE.md |

---

## Migration Map

| Old Section | New Location |
|---|---|
| Primary Goal | `docs/prd/active.md` "Today's Outcome" (done-state + evidence) |
| TDD Protocol | `AGENTS.md` §2 (unchanged) + PRD FR-2 (daily planning gate) |
| What actually happened | `docs/prd/active.md` Learning Log — Execute gate |
| What surprised us | `docs/prd/active.md` Learning Log — Plan gate |
| Backlog deltas | `docs/prd/active.md` Learning Log — Verify gate |
| Carry over | Next session's "Today's Outcome" |
| Daily issue queries | `scripts/board-sync.sh next` + `gh project item-list` for "Needs human" |
