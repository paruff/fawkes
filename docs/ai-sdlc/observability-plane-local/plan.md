# Plan: the observability plane check run from a laptop (#3164)

> **Fable is unavailable and excluded.** No step assumes it. Planned under Goal 2 (#3253).

| | |
|---|---|
| Issue | #3164 |
| Primary milestone | 0.5 Self-serve delivery |
| Secondary milestones | — |
| Milestone flag | `milestone-forward`, blocked by 0.4 Golden paths you can trust |
| Track | `cluster`, access `staging` (= `fawkes-dev-aks`). Goal 1: needs live Tempo and Prometheus data from AKS. |
| Planned by | Claude Code, Opus 5.5, with read access to `fawkes-dev-aks`: decomposition, drafting, format check and approval recommendation |
| ready-for-factory | **no**: the owner decides close or fix (D1) |
| ready-for-build | **no**: same |
| Sign-off | @paruff: pending |

## Objective

Either close #3164 because the platform has no gap, or make `scripts/validate-golden-path-observability.sh` give the same result from a laptop as from the runner.

## State on 2026-12-18

On the `fawkes-lan` runner the plane passes: run 49830726159 (2026-12-16) found 5 recent Tempo traces and 6 Prometheus series for `python-fawkes-path` in `staging`. The two failures happen only when the script runs from a laptop, through a local port-forward. The script's Prometheus query is `up{job=~".*python-fawkes-path.*"}`; Prometheus does hold `up{namespace=~"staging|fawkes",pod=~"python-fawkes-path.*"}`.

## Decision for the owner

**D1.** (A) Close #3164: the nightly run is the source of truth and passes. (B) Fix the local run: wait for the port-forward to answer before querying, and select by `namespace` and `pod` labels instead of `job`. **Recommendation: B, small**: contributors run the planes locally, and a check that fails on a laptop teaches people to ignore it. If the owner prefers A, close with the run link.

## Tasks (option B)

| # | Task | Effort | Executor | Depends on |
|---|---|---|---|---|
| 1 | Owner answers D1 | S | owner | — |
| 2 | Run the script's two queries by hand from a laptop and from the runner; record which part returns empty (port-forward race, label name or tag name) | S | Claude Code Sonnet (Cluster, staging) | 1 |
| 3 | Failing bats test with a stub that answers late, then a readiness wait for the port-forward | S | Claude Code Sonnet | 2 |
| 4 | Query by `namespace`/`pod` and the Tempo tag the exporter really sets; bats test first | S | Claude Code Sonnet | 2 |

## Acceptance criteria

1. Cluster-state check: from a laptop, the script finds Tempo traces and Prometheus series for `python-fawkes-path` in `staging` (output pasted).
2. The nightly run still passes the observability plane (run link).
3. A bats test fails when the port-forward answers late without the wait, and passes with it.

## Verification Strategy

bats offline; criteria 1 and 2 against `fawkes-dev-aks` from a laptop and from the runner.

## Factory spec block

- **Spec.** Objective, state, decision and tasks above. Scenario: a contributor runs the observability plane from a laptop and gets the same PASS the nightly run gets. Out of scope: changes to Tempo, Prometheus or the OTel collector.
- **Acceptance criteria.** 1 to 3 above.
- **Queue entry.** Project #7 "Needs human", Gate "Decision"; then "Ready for agent", label `claude-code`, P3, cluster access `staging`.
- **Worker constraint.** One PR, under 400 lines, at most 5 files.
- **Automated checks.** bats, shellcheck, pre-commit, pr-size, commit-lint, the nightly run. A worker could loosen the query until anything matches; the reviewer checks it still names the service.
- **Merge gate.** Human reviewer (@paruff); no self-merge; never auto-merge.
- **Out-of-scope guard.** Only `scripts/validate-golden-path-observability.sh` and its tests. No `platform/`, no `.github/workflows/`, no agent settings.
