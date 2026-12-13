# Spec: lean planning system for fawkes

**Traces to:** [`intent.md`](intent.md) | **Plan:** [`plan.md`](plan.md) | **PRD Goal:** G1 (planning collapse)

## Decisions (owner, <date>)

| ID | Question | Answer |
|---|---|---|
| D1 | How many planning horizons? | Three: Suite Vision (years/months), Repo PRD (weeks), Feature Plans (feature). Plus Project #7 for execution. |
| D2 | Where does the PRD live? | `docs/prd/active.md` — single file, 30-day rolling, traces to suite phase gate. |
| D3 | What replaces EXECUTION_QUEUE.md? | PRD "Goals (next 30 days)" + Project #7 queries (`scripts/board-sync.sh next`). |
| D4 | What replaces plan-for-the-day.md? | PRD "Today's Outcome" (session start) + "Learning Log" (session end). |
| D5 | How is drift detected? | `scripts/weekly-audit.sh` runs at sprint boundary; PRD Learning Log is the only formal upward feedback path. |
| D6 | What automation for Project #7? | `scripts/board-sync.sh` with claim/pr-ready/blocked/next/create-goal/waiting-on-me/audit commands. |
| D7 | Where are archived docs stored? | `docs/archive/` with ARCHIVED header pointing to replacement. |
| D8 | Does this change the feature intent/spec/plan template? | No — `docs/ai-sdlc/README.md` remains the template. This PRD enforces traceability headers. |
| D9 | What code paths does the artifact chain check cover? | `.artifact-chain-paths` lists: `platform/`, `services/`, `charts/`, `infra/`, `extensions/`, `scripts/`. |

## Acceptance Criteria

- **AC-LEAN-01** All 4 legacy docs (VISION.md, MILESTONES.md, EXECUTION_QUEUE.md, plan-for-the-day.md) archived to `docs/archive/` with replacement headers.
- **AC-LEAN-02** `docs/planning/LEAN_PLANNING_SYSTEM.md` added as canonical reference for the 3-artifact system.
- **AC-LEAN-03** `docs/planning/UFawkes_VISION_DRAFT.md` added as draft suite-level vision.
- **AC-LEAN-04** `docs/prd/active.md` updated with "Today's Outcome" and "Learning Log" sections.
- **AC-LEAN-05** `scripts/board-sync.sh` executable, shellcheck-clean, implements all 7 commands.
- **AC-LEAN-06** `scripts/weekly-audit.sh` executable, shellcheck-clean, implements all 8 audit checks.
- **AC-LEAN-07** Artifact chain CI check passes for this PR (this plan.md with Verification Strategy exists).
- **AC-LEAN-08** Pre-commit hooks pass (markdown lint, shellcheck, shfmt, gitleaks, mkdocs validate).

## Design

### Artifact Chain Enforcement

`.github/workflows/artifact-chain.yml` runs `scripts/check-artifact-chain.sh` on every PR:
- Rule 1: Code changes under `.artifact-chain-paths` require a `plan.md` with `## Verification Strategy`
- Rule 2: Every `spec.md` must have an `intent.md` in branch history

### Traceability Headers (Mandatory)

| Artifact | Must Reference |
|---|---|
| `uFawkes.dev/VISION.md` | — (root) |
| `suite-release/plan.md` | `VISION.md` phase gates |
| `fawkes/docs/prd/active.md` | `VISION.md` → `suite-release` Phase N (Release Name) |
| `docs/ai-sdlc/<feature>/intent.md` | `prd/active.md` goal + `suite-release` plane |
| `docs/ai-sdlc/<feature>/spec.md` | `intent.md` + acceptance criteria |
| `docs/ai-sdlc/<feature>/plan.md` | `spec.md` + PRD goal mapping |
| Project #7 goal issue | `plan.md` Goals table row |

### Project #7 Integration

Board fields: Status (Backlog/Ready for agent/In Progress/Needs human/Blocked/Done), Priority (P0-P3), Gate (intent/spec/plan/PR review/merge/release), Release (fawkes Alpha, etc.), Routing (labels: `goal`, `claude-code`, `opencode`, `model:*`).

Sync direction: PRD → Board (never Board → PRD). `scripts/board-sync.sh create-goal` creates goal issues from plan.md rows.

## Interfaces

- `scripts/board-sync.sh` — gh CLI wrapper for Project #7 operations
- `scripts/weekly-audit.sh` — drift detection across PRD, Board, Feature Plans, Archived docs
- `.artifact-chain-paths` — configurable code paths for artifact chain check
- `docs/ai-sdlc/README.md` — feature intent/spec/plan template (unchanged)

## Design Tokens / Visual Standards

N/A — documentation and scripts only.

## Pipeline Invariants

- Conventional Commits on every commit (enforced by `ci-commit-lint.yml`)
- PR ≤ 400 lines (CI blocks; override = `large-pr-approved` label)
- No secrets in git (`gitleaks` + pre-commit)
- `goal:` issues on Project #7 for releases
