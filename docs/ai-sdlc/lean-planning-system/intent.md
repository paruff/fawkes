# Intent: lean planning system for fawkes

**Traces to:** suite release plan Phase 6 (fawkes Alpha) → AC-SUITE-03 (fawkes#2174) | **Epic:** #2174

## Problem

fawkes has 7 scattered planning documents (VISION.md, MILESTONES.md, EXECUTION_QUEUE.md, plan-for-the-day.md, docs/BACKLOG.md, plus per-feature intent/spec/plan) that duplicate state, drift silently, and don't trace to the suite phase gates. Agents and maintainers waste time reconciling which doc is current.

The artifact chain (`intent.md → spec.md → plan.md`) exists for features but isn't enforced by CI, so it drifts. The suite-level vision and phase gates live in `uFawkes.dev` but repo PRDs don't explicitly trace to them.

## Proposed Outcome

A collapsed 3-artifact lean system with explicit traceability:
- **Years/Months:** `uFawkes.dev/VISION.md` + `suite-release/plan.md` (Phase 0–6 gates)
- **Weeks:** `fawkes/docs/prd/active.md` (30-day rolling PRD, traces to suite phase)
- **Feature:** `fawkes/docs/ai-sdlc/<feature>/intent.md → spec.md → plan.md` (each traces up)
- **Today/Execute:** Project #7 (GitHub Projects) — single source of truth for STATUS + ROUTING

Governance rule: when documents disagree, **lower horizon wins** (closer to execution). PRD is the single source of truth for this repo's weekly priorities. Project #7 is the rendered view — never edited by hand for scope changes.

Automation: `scripts/board-sync.sh` (claim, pr-ready, blocked, next, create-goal) and `scripts/weekly-audit.sh` (PRD↔Board↔Feature Plan drift detection) keep the chain honest.

## Affected Users and Systems

- Agents (Claude Code, opencode) — need clear daily task source
- Maintainer (@paruff) — needs single planning surface, not 7 docs
- Suite release automation — needs traceable phase gates

## Constraints

- Must not break existing feature intent/spec/plan conventions
- Must enforce artifact chain via CI (`.github/workflows/artifact-chain.yml`)
- Must archive old docs with clear replacement pointers
- No Terraform/K8s/ArgoCD changes — pure documentation and scripts

## Non-Goals

- Changing the suite vision or phase gates (those live in uFawkes.dev)
- Changing feature intent/spec/plan template (that's in `docs/ai-sdlc/README.md`)
- Building a UI for planning (Project #7 is the execution surface)

## Open Questions

- When does the artifact chain check become required? (After green on main + several PRs)
- How to handle pre-existing features with missing spec.md? (Flag in weekly audit)
