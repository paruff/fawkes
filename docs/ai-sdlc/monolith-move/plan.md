# Plan: path to Beta phase 4, move services into the two monoliths (#2301)

> **Fable is unavailable and excluded.** No step assumes it. Planned under Goal 2 (#3253).

| | |
|---|---|
| Issue | #2301 (delivers #2116 step 3; phase 4 of `docs/ai-sdlc/path-to-beta/plan.md`) |
| Primary milestone | Scale |
| Secondary milestones | — |
| Milestone flag | `milestone-forward`, blocked by Software factory (the milestone order). Phase 1 (#2299) is closed, so the code work itself is unblocked. |
| Track | `duet`. No cluster access needed: moves service code into two monoliths; the issue says no cluster (Goal 1). Deployment is phase 5. |
| Planned by | Claude Code, Opus 5.5: decomposition, drafting, format check and approval recommendation |
| ready-for-factory | **yes** for the pilot pair (`insights`, `friction-bot`) |
| ready-for-build | **yes** for the pilot; waves A to C wait on the pilot review (task 3) |
| Sign-off | @paruff: pending |

## Objective

Each mapped service's code runs inside its monolith (`services/fawkes-telemetry-engine/`, `services/fawkes-devex-service/`) with its own tests green, one service per pair of small PRs.

## State on 2026-12-18

Both monoliths exist with only `app/main.py` and `tests/test_health.py`. No service has moved. Owner decisions of 2026-11-11 stand: `vsm` → DevEx; `dora-metrics` and `experimentation` → telemetry engine; `friction-cli` and `feedback-cli` stay CLIs; `data-api` and `mcp-k8s-server` are undecided (leave them, open a `Decision:` issue). Approved for this phase: tasks over five files per service move, catalog descriptor edits, and edits to the four per-service workflows.

## Recipe per service (two PRs)

- **PR 1, move.** `git mv services/<svc>/app services/<monolith>/app/<module>` and the same for `tests`. Change only import lines, mount the router in `app/main.py`, add needed pins (`==`) to the monolith's `requirements.txt`. Red first: a test that the service's health route answers inside the monolith, failure pasted. Leave `migrations/` and `alembic.ini` in place.
- **PR 2, clean up.** Delete what remains of `services/<svc>/` except `migrations/`, `alembic.ini`, `catalog-info.yaml`; move README content to `services/<monolith>/docs/<module>.md`.

## Tasks

| # | Task | Effort | Executor | Depends on |
|---|---|---|---|---|
| 1 | Pilot: `insights` into the telemetry engine (2 PRs) | M | Claude Sonnet (Duet) | — |
| 2 | Pilot: `friction-bot` into the DevEx service (2 PRs) | M | Claude Sonnet (Duet) | — |
| 3 | Pilot review recorded here: did GitHub count renames against the 400-line gate, what the recipe got wrong | S | Claude Opus (Duet) | 1, 2 |
| 4 | Wave A: characterisation tests first for `discovery-metrics`, `analytics-dashboard`, `experimentation`; then moves, plus `feedback`, `feedback-bot` | L | Claude Sonnet (Duet) | 3 |
| 5 | Wave B: `anomaly-detection`, `smart-alerting`, `nps`, `devex-survey-automation`, `ai-code-review`; one PR per service removes its own workflow and the discovery exclusion (`github-actions` skill) | L | Claude Sonnet (Duet) | 4 |
| 6 | Wave C: `space-metrics`, `dora-metrics`, `vsm`; code only, `platform/apps/` entries stay for phase 5 | L | Claude Sonnet (Duet) | 5 |
| 7 | `Decision:` issue for `data-api` and `mcp-k8s-server`, options inline | S | Claude Haiku (Duet) | — |

Before each pick, grep the service for `httpx`/`requests` calls to other services and confirm the edges below still hold.

## Acceptance criteria

1. Every service in waves Pilot to C is a module under its monolith; its old directory holds no Python outside `migrations/`. Test: `tests/unit` check that lists Python files under the old paths.
2. Each monolith's suite is green in `service-python-tests.yml`, and the test-file count equals the old total (both counts pasted).
3. Imports: `feedback-bot → feedback`, `devex-survey-automation → nps`, `analytics-dashboard → experimentation`. HTTP stays for `friction-bot → insights`, `friction-cli → insights`, `feedback-cli → feedback`, `devex-survey-automation → space-metrics`, `analytics-dashboard → feedback`. Test: an import-graph unit test.
4. `services/location.yaml` lists only files that exist. Test: its existing validator.

## Verification Strategy

`pytest` per monolith locally and in CI, the import-graph test, the location validator, and the pasted test-file counts. No cluster.

## Factory spec block

- **Spec.** Objective, state, recipe and tasks above. Scenario: a developer runs one monolith image and every former service's routes and tests are there. Out of scope: deployment (phase 5), `platform/`, `data-api`, `mcp-k8s-server`, #1792.
- **Acceptance criteria.** 1 to 4 above.
- **Queue entry.** Tasks 1, 2, 7: Project #7 "Ready for agent", label `claude-code`, P2. Tasks 4 to 6 after task 3.
- **Worker constraint.** One service per PR pair, each PR under 400 lines; if a move can't fit, ask the owner for `large-pr-approved` (never apply it).
- **Automated checks.** `service-python-tests.yml`, pre-commit (ruff, mypy baseline), coverage floor, artifact-chain (each PR edits its row here), pr-size, commit-lint. A worker could edit an assertion or drop a test to pass; forbidden, and the reviewer checks that no assertion changed in moved tests.
- **Merge gate.** Human reviewer (@paruff); no self-merge; never auto-merge.
- **Out-of-scope guard.** No `platform/`, no `.github/workflows/` except the four approved per-service workflows in wave B, no agent settings, never more than one service per PR.
