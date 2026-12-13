# Fawkes — Execution Queue (ARCHIVED)

> **Archived:** 2026-12-05 | **30-day PRD Goals:** `docs/prd/active.md` | **Execution surface:** Project #7 queries

---

This file previously served as the weekly priority queue (P0-P3) with routing. The **PRD Goals** now define weekly priorities. **Project #7** is the execution surface — use gh CLI queries, not this file.

**Do not update this file.** Update `docs/prd/active.md` and use `scripts/board-sync.sh`.

---

## Quick Links

| Purpose | Command / Location |
|---|---|
| This week's priorities | `docs/prd/active.md` Goals section |
| Next claimable item (opencode) | `./scripts/board-sync.sh next` |
| Items waiting on you | `gh project item-list 7 --owner paruff --query 'status:"Needs human" is:open assignee:@me'` |
| Create goal issue from plan | `./scripts/board-sync.sh create-goal "Title" "plan.md row" "AC" "route" "P0"` |
| Weekly audit (PRD ↔ Board) | `./scripts/weekly-audit.sh` |
| Feature plan goals | `docs/ai-sdlc/<feature>/plan.md` Goals table |
