# ARCHIVED: Fawkes — Execution Queue

> **Archived:** 2026-12-05 | **Replaced by:** `fawkes/docs/prd/active.md` (Goals 1-N) + Project #7 queries

---

This document previously served as the weekly priority queue (P0-P3) with routing labels. The **30-day PRD Goals** now serve this purpose, and **Project #7** is the execution surface. The PRD "Today's Outcome" replaces the daily plan.

**Do not update this file.** Update the PRD and use Project #7 queries instead.

---

## Original Content (Preserved for Reference)

### Priority Tiers

- **P0:** Blocks release/phase gate (security, Alpha items)
- **P1:** This sprint (DORA, golden paths, infra, portal, SSO)
- **P2:** Next sprint (CFR verification, SRE, EKS prep)
- **P3:** Backlog

### Goals Table (Mapped to Project #7)

| # | Goal | Issue | Criteria | Route | Priority |
|---|---|---|---|---|---|
| G0 | Board reset | #2298 | — | claude-code | P0 |
| G1 | Alpha ships | #1804 | AC-BETA-06 | claude-code | P0 |
| G2 | DORA panels | #2314 | AC-BETA-05 | claude-code + opencode | P1 |
| G3 | Golden paths on AKS | #2352 | AC-BETA-02 | claude-code | P0 |
| G4 | Tagged releases | #2353 | AC-BETA-03 | claude-code | P1 |
| G5 | Backstage live | #2354 | AC-BETA-01 | claude-code | P1 |
| G6 | SSO | #2190 | AC-BETA-04 | claude-code (Opus) | P1 |
| G7 | Adopter ships | #2355 | AC-BETA-01,07 | claude-code | P0 |

### Sequence & Dependencies

G1 → G3 cluster steps; G5 needs #1797; G6 needs G5; G7 needs G2-G6.

### Risks & Mitigations

Holidays, cluster rebuild, parallel reviews, language parity, evidence pressure.

### Bottom-Up Feedback

`plan-for-the-day.md` retrospective → folds into this queue.

---

## Migration Map

| Old Section | New Location |
|---|---|
| P0-P3 priority tiers | `docs/prd/active.md` Goals (numbered 1-N) |
| Goals table → Project #7 | `docs/prd/active.md` Goals → `board-sync.sh create-goal` |
| Sequence/dependencies | `docs/ai-sdlc/<feature>/plan.md` Sequence section |
| Risks | `docs/ai-sdlc/<feature>/plan.md` Risks section |
| Bottom-up feedback | `docs/prd/active.md` Learning Log (per session) |
| Daily "next up" query | `scripts/board-sync.sh next` |
| Weekly audit | `scripts/weekly-audit.sh` (PRD ↔ Project #7) |
