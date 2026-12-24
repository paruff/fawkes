# Plan: the deployment configuration file (#3076)

> **Fable is unavailable and excluded.** No step assumes it. Planned under Goal 2 (#3253).

| | |
|---|---|
| Issue | #3076 (parent of #3077 to #3081) |
| Primary milestone | 0.7 Heads-up display |
| Secondary milestones | 0.8 Live status (#2976 needs host-neutral config), 1.0 Come as you are |
| Milestone flag | `milestone-forward`, blocked by 0.6 Install from releases. The design can be written now; nothing it unblocks ships before 0.6. |
| Track | `duet`. No cluster access needed: design document (Goal 1). |
| Planned by | Claude Code, Opus 5.5: decomposition, drafting, format check and approval recommendation |
| ready-for-factory | **yes**: D1 and D2 answered on #3076 (2026-12-18) |
| ready-for-build | **yes** for #3077: ADR-045 accepted 2026-12-24. #3078, #3080 and #3081 follow it |
| Sign-off | @paruff: ADR-045 accepted 2026-12-24 |

## Objective

A design note and an ADR, Accepted by the owner, that say what `fawkes.config.yaml` holds, who writes it and when, where it is stored, and how the validator (#3077), renderer (#3078), second Git host (#3079), guided command (#3080) and adopter docs (#3081) use it.

## State on 2026-12-18

`design.md` in this folder already lists the hardcoded deployment choices: DNS domain `platform.ufawkes.dev` (Tekton webhook Ingress, `infra/azure-argocd/values-aks.yaml`, Grafana host), GitHub as Git host (webhook IP allowlist, `github-push-listener`, the template's `github:webhook` step, `GITHUB_*` secrets), issuer `letsencrypt-prod`, Azure resources in `infra/azure*`, GHCR, OpenBao (ADR-037). `platform/apps/backstage/platform-endpoints.yaml` (#3075) is the first value already moved out. No ADR exists.

## Decisions for the owner (options inline)

- **D1. Where the file lives.** (A) At the root of the deployment repo, which for an adopter is their fork; a renderer writes `platform/` overrides and `infra/` tfvars from it. (B) Only as Terraform variables in `infra/`, passed to Helm through Argo CD values. (C) In a separate per-adopter config repo that Argo CD reads as a second source. **Recommendation: A.** One file in the repo Argo CD already reads keeps GitOps as the source of truth and needs no second repo; C can come later for adopters who must not fork.
- **D2. Do SaaS-or-self-hosted choices change which `platform/apps/` deploy?** (A) Yes: the ApplicationSet generators skip apps the config marks SaaS. (B) No: every app deploys and SaaS mode only changes endpoints. **Recommendation: A**, because self-hosting an unused SonarQube costs a node.

## Tasks

| # | Task | Effort | Executor | Depends on |
|---|---|---|---|---|
| 1 | Owner answers D1 and D2 on #3076 | S | owner | — |
| 2 | Extend `design.md`: schema outline, writer and timing, storage, how each of #3077 to #3081 uses it, what stays out of scope (Terraform modules are parameterised, not chosen) | M | Claude Opus (Duet) | 1 |
| 3 | Worked example: this deployment (GitHub + Azure) as `fawkes.config.yaml`, one row per hardcoded item above with the key that supplies it | S | Claude Sonnet (Duet) | 2 |
| 4 | ADR in `docs/adr/` with the `adr-writer` skill, status Proposed until the owner accepts | S | Claude Sonnet (Duet) | 2 |
| 5 | Comment on #3077 to #3081 naming the ADR decision each depends on | S | Claude Haiku (Duet) | 4 |

## Acceptance criteria

1. The ADR is merged with status Accepted and records the owner's D1 and D2 answers. Test: `adr-writer` lint (`.agents/skills/_lint`) passes on the ADR.
2. The worked example covers every hardcoded item listed under "State". Test: a reviewer checklist in the PR maps each item to a config key; none is unmapped.
3. Each of #3077 to #3081 cites its decision. Test: link check in the PR description.

## Verification Strategy

Docs only: `mkdocs build --strict` passes (pre-push hook), the ADR lint passes, and the reviewer ticks the mapping table. No cluster check: nothing deploys.

## Factory spec block

- **Spec.** Goal, state, decisions and tasks above. Scenario: an adopter on GitLab + AWS reads the ADR and knows which file to write and what each key changes. Out of scope: code, schemas in JSON (#3077), renderers (#3078).
- **Acceptance criteria.** 1 to 3 above.
- **Queue entry.** Project #7 "Needs human", Gate "Decision" until D1/D2 are answered; then "Ready for agent", label `claude-code`, priority P2.
- **Worker constraint.** One PR for tasks 2 to 4 (docs, under 400 lines); task 5 is comments only.
- **Automated checks.** pre-commit (`make lint`), `ci-commit-lint.yml`, pr-size, docs build. A worker could mark the ADR Accepted itself; the merge gate prevents it because only the owner changes the status.
- **Merge gate.** Human reviewer (@paruff); no self-merge; never auto-merge.
- **Out-of-scope guard.** No edits outside `docs/ai-sdlc/deployment-config/` and `docs/adr/`. Never `.github/`, `platform/`, `infra/`, agent settings.
