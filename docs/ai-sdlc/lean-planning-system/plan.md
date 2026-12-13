# Plan: lean planning system for fawkes

**Traces to:** [`spec.md`](spec.md) → [`intent.md`](intent.md) | **Epic:** #2174
| **Status:** Project #7 | **PRD Goal:** G1 (planning collapse)

Collapses 7 scattered planning docs into 3-artifact lean system + Project #7 execution surface. Adds automation scripts for board sync and weekly audit.

## Goals (→ Project #7 Goal Issues)

| # | Goal | Issue | Criteria | Route | Priority |
|---|---|---|---|---|---|
| 1 | Archive legacy docs with replacement headers | #2174 | AC-LEAN-01 | `opencode,model:nemotron-3-ultra` | P0 |
| 2 | Add LEAN_PLANNING_SYSTEM.md canonical reference | #2174 | AC-LEAN-02 | `opencode,model:nemotron-3-ultra` | P0 |
| 3 | Add UFawkes_VISION_DRAFT.md draft suite vision | #2174 | AC-LEAN-03 | `opencode,model:nemotron-3-ultra` | P0 |
| 4 | Update PRD with Today's Outcome + Learning Log | #2174 | AC-LEAN-04 | `opencode,model:nemotron-3-ultra` | P0 |
| 5 | Add board-sync.sh Project #7 automation | #2174 | AC-LEAN-05 | `opencode,model:nemotron-3-ultra` | P0 |
| 6 | Add weekly-audit.sh drift detection | #2174 | AC-LEAN-06 | `opencode,model:nemotron-3-ultra` | P0 |
| 7 | Pass artifact chain CI check | #2174 | AC-LEAN-07 | `opencode,model:nemotron-3-ultra` | P0 |
| 8 | Pass all pre-commit hooks | #2174 | AC-LEAN-08 | `opencode,model:nemotron-3-ultra` | P0 |

## Sequence

```text
week        1
G1 Archive  ██████████
G2 Add ref  ██████████
G3 Add vis  ██████████
G4 Update   ██████████
G5 Add sync ██████████
G6 Add audit ████████
G7 Chain    ██████████
G8 Hooks    ██████████
```

| Goal | Depends on | Why |
|---|---|---|
| G7 | G1-G6 | Artifact chain check requires plan.md with Verification Strategy for scripts/ changes |
| G8 | G1-G6 | Pre-commit runs on all new/changed files |

## Risks

| Risk | Mitigation |
|---|---|
| Artifact chain check fails on this PR (chicken-egg) | This plan.md includes Verification Strategy; check should pass once committed |
| Agents confused by new planning locations | LEAN_PLANNING_SYSTEM.md is canonical reference; PRD "Today's Outcome" is daily anchor |
| Existing features missing spec.md | Weekly audit flags them; not blocked by this PR |
| Project #7 not yet configured | Scripts are idempotent; board setup is separate (`scripts/setup-suite-board.sh`) |

## Verification Strategy

| Criterion | Evidence | How |
|---|---|---|
| AC-LEAN-01 | 4 files in `docs/archive/` with ARCHIVED header | `ls docs/archive/ && grep -l ARCHIVED docs/archive/*` |
| AC-LEAN-02 | `docs/planning/LEAN_PLANNING_SYSTEM.md` exists | `test -f docs/planning/LEAN_PLANNING_SYSTEM.md` |
| AC-LEAN-03 | `docs/planning/UFawkes_VISION_DRAFT.md` exists | `test -f docs/planning/UFawkes_VISION_DRAFT.md` |
| AC-LEAN-04 | PRD has Today's Outcome + Learning Log | `grep -q "Today's Outcome" docs/prd/active.md && grep -q "Learning Log" docs/prd/active.md` |
| AC-LEAN-05 | `board-sync.sh` executable, passes shellcheck | `test -x scripts/board-sync.sh && shellcheck scripts/board-sync.sh` |
| AC-LEAN-06 | `weekly-audit.sh` executable, passes shellcheck | `test -x scripts/weekly-audit.sh && shellcheck scripts/weekly-audit.sh` |
| AC-LEAN-07 | Artifact chain check passes | `bash scripts/check-artifact-chain.sh HEAD HEAD` |
| AC-LEAN-08 | Pre-commit hooks pass | `pre-commit run --all-files` |

## Harnesses and Models

| Work | Harness and Model | Label |
|---|---|---|
| Archive docs, add references, update PRD | opencode, Nemotron 3 Ultra | `opencode,model:nemotron-3-ultra` |
| Write shell scripts (board-sync, weekly-audit) | opencode, Nemotron 3 Ultra | `opencode,model:nemotron-3-ultra` |
| Verify pre-commit, artifact chain | opencode, Nemotron 3 Ultra | `opencode,model:nemotron-3-ultra` |

**Rules:** Security/RBAC/secrets/`infra/` → always `goal` + Claude Code. Free-tier models never get security work.

## Exit Criteria

- [ ] #2174 closed with AC-LEAN-01 to AC-LEAN-08 each linking evidence
- [ ] Artifact Chain check passes on this PR
- [ ] Pre-commit hooks pass locally and in CI
- [ ] Project #7 goal issues created from this plan's Goals table (via `board-sync.sh create-goal`)
