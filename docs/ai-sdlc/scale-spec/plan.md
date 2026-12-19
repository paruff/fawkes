# Plan: write the Scale spec and plan (#2356)

> **Fable is unavailable and excluded.** No step assumes it. Planned under Goal 2 (#3253).

| | |
|---|---|
| Issue | #2356 |
| Primary milestone | Scale |
| Secondary milestones | — |
| Milestone flag | `milestone-forward`, blocked by Software factory (Scale follows it, owner 2026-12-16) and by the Beta goals closing (the issue's own start rule) |
| Track | `duet`. No cluster access needed: spec and plan only (Goal 1). |
| Planned by | Claude Code, Opus 5.5: decomposition, drafting, format check and approval recommendation |
| ready-for-factory | **no**: the load and SLO criteria need numbers only the owner can give (Q1 below) |
| ready-for-build | **no**: same, and the issue starts only when the Beta goals close |
| Sign-off | @paruff: pending |

## Objective

`docs/ai-sdlc/client-scale-delivery/` gains a Goal 2 (Scale) spec and plan with numbered, measurable criteria for: a separate production cluster, SLOs and alerting, load at the target rate, Knative and KEDA, Valkey (#2189), AKS to EKS, the third golden path, and incident practice. Each criterion names its evidence, and each outcome gets a `goal` issue.

Note: the third golden path (JavaScript) moved into Beta on 2026-12-11 (#2992). The spec replaces it with "a fourth path chosen by demand" or drops it; the owner confirms which.

## Question for the owner (blocks tasks 2 and 3)

**Q1. What "millions of transactions" means:** per day or per month, the peak rate (requests per second), and the latency target (p95 or p99 in ms). Suggested default if the owner wants one: 1 million requests per day, peak 50 rps, p95 under 300 ms for a golden-path service.

## Tasks

| # | Task | Effort | Executor | Depends on |
|---|---|---|---|---|
| 1 | Re-read `client-scale-delivery/spec.md` section "Goal 2" and list what changed since (JavaScript in Beta, prod namespace on AKS, Software factory before Scale) | S | Claude Sonnet (Duet) | — |
| 2 | Spec section: one numbered criterion per outcome, each with evidence (a run, a dashboard, a test) | L | Claude Opus (Duet) | 1, Q1 |
| 3 | Plan section: batches and a Verification Strategy | M | Claude Sonnet (Duet) | 2 |
| 4 | One `goal` issue per outcome in the Scale milestone, linked from the plan | S | Claude Haiku (Duet) | 3 |

## Acceptance criteria

1. Spec and plan sections merged; every criterion names its evidence. Test: reviewer check, no criterion without evidence.
2. Load and SLO criteria use the owner's Q1 numbers. Test: the numbers in the spec match the owner's answer on #2356.
3. One `goal` issue per outcome, linked from the plan. Test: `gh issue list --milestone Scale --label goal` matches the plan's list.

## Verification Strategy

Docs build and owner approval; criterion 3 by issue-list comparison. Dry run only; no cluster.

## Factory spec block

- **Spec.** Objective, question and tasks above. Scenario: an adopter asks "will Fawkes hold our peak?" and the spec answers with a number and the test that proves it. Out of scope: building any Scale component, provisioning EKS.
- **Acceptance criteria.** 1 to 3 above.
- **Queue entry.** Project #7 "Needs human", Gate "Decision" (Q1); then "Ready for agent", label `claude-code`, P2, once the Beta goals close.
- **Worker constraint.** Two PRs (spec, plan), each under 400 lines.
- **Automated checks.** pre-commit, `ci-commit-lint.yml`, pr-size, docs build. A worker could invent load numbers; criterion 2 ties them to the owner's answer.
- **Merge gate.** Human reviewer (@paruff); no self-merge; never auto-merge.
- **Out-of-scope guard.** Only `docs/ai-sdlc/client-scale-delivery/` and new issues. Never `infra/`, `platform/`, `.github/`, agent settings.
