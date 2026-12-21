# Plan: name make targets after who uses them and what they get (proposal)

Owner ask (2026-12-21): script and make target names should describe the member or user journey and its value. Today
many names describe how the repo was built (`validate-e2`, `validate-at-e3-007`, `validate-plane-portal`) rather than
what running them gives someone. This is a proposed map for the owner to edit; nothing is renamed until it is agreed.

## Who runs make targets

1. **Contributor**: someone changing the Fawkes repo. Journey: set up a clone, check a change, preview the docs.
2. **Platform operator**: someone running Fawkes. Journey: start a platform (local or Azure), reach its tools, see
   what is running, prove a release, tear down.
3. **Member of a delivery team**: someone using Fawkes (the member journeys in `tests/acceptance/member_journeys/`).
   They don't run make; operators run targets that *prove a member journey works*, so those targets are named after
   the member journey they prove.

## Proposed names

Rule: verb first, the thing the person gets after it, no epic or acceptance-test IDs. Old names keep working as
aliases until the owner retires them (option 2 in the channel).

### Contributor: set up and check a change

| Today | Proposed | What the person gets |
| ----- | -------- | -------------------- |
| `pre-commit-setup` | `setup-my-clone` | Hooks installed and pinned |
| `hooks-env` | (keep, internal) | |
| `doctor` | `check-my-setup` | Whether this clone's checks really run |
| `hooks-doctor` | `explain-my-hooks` | Which hook runs where, and its CI twin |
| `check-deps` | `check-my-tools` | Missing local tools named |
| `validate` / `lint` | `check-my-change` | Every pre-commit hook on all files, no cluster |
| `format` | `fix-formatting` | Files formatted |
| `format-check` | `check-formatting` | Fails if anything needs formatting |
| `test-unit` | `test-fast` | Unit tests, seconds |
| `test-infra` | `check-infra` | IaC and manifest gates, no cluster |
| `test-policies` | `check-policies` | Kyverno policy tests, no cluster |
| `docs-serve` | `preview-docs` | The docs site at localhost |
| `docs-build` | `build-docs` | (already says it) |

### Operator: start, reach, watch, prove, tear down

| Today | Proposed | What the person gets |
| ----- | -------- | -------------------- |
| `dev-up` | `start-local-platform` | A local Fawkes on k3d |
| `dev-status` | `show-local-platform` | Its URLs and sign-in details |
| `dev-down` | `stop-local-platform` | The k3d cluster gone |
| `azure-plan` | `plan-azure-platform` | What Terraform would change |
| `azure-apply` | `build-azure-platform` | The AKS platform applied |
| `azure-destroy` | `destroy-azure-platform` | (already says it) |
| `azure-refresh-kubeconfig` | `connect-to-azure-platform` | A working kubeconfig |
| `access`, `access-argocd`, `access-backstage`, `access-grafana` | `open-portals`, `open-argocd`, `open-backstage`, `open-grafana` | A port-forward and sign-in details |
| `argocd-status` / `argocd-diff` / `argocd-sync` | `show-deployments` / `show-drift` / `deploy-from-git` | What Argo CD runs, what differs from Git, a sync |
| `check-lan-cluster` | `check-lan-health` | Healthy, degraded or unreachable |
| `test-live-lan` | `prove-release-on-lan` | The release gate |
| `test-full` | `prove-release-nightly` | The nightly gate |

### Operator: prove a member journey works

| Today | Proposed | Member journey it proves |
| ----- | -------- | ------------------------ |
| `validate-at-beta-04` | `prove-sign-in` | Sign in (AC-BETA-04) |
| `validate-plane-portal` | `prove-portal` | One front door (Backstage) |
| `test-e2e-integration` | `prove-scaffold-to-metrics` | Scaffold, deploy, see metrics |
| `validate-plane-platform-e2e` | `prove-golden-path` | Golden paths (AC-BETA-02) |
| `validate-plane-devsecops` | `prove-security-checks` | Security (AC-BETA-06) |
| `validate-plane-observability` | `prove-observability` | See how my service runs |
| `validate-plane-gitops`, `validate-plane-cluster`, `validate-plane-registry` | `prove-gitops`, `prove-cluster`, `prove-registry` | The platform planes under every journey |

### Epic and acceptance-test targets

`validate-e0` to `validate-e3`, `validate-all`, `validate-at-e0-*`, `validate-at-e2-*`, `validate-at-e3-*`,
`validate-epic-3-final`, `validate-discovery-metrics` and `validate-issue-112` (32 targets) check what each epic built.
Proposal: group them by the service or capability they prove (for example `prove-ai-code-review` for
`validate-at-e2-007`, `prove-feature-flags` for `validate-at-e3-006`), and leave them out of the default `make help`
so it shows the journeys above first. Which of these still matter is for the owner to say.

Built (owner's pick, 21 Dec): the 33 targets, `validate-at-e1-004` included, are out of the default
`make help`; `make list-epic-checks` lists them under what they prove. Their names and behaviour are unchanged.

### Scripts

Scripts are called by CI, hooks and other scripts, so renaming them touches more files. Proposal: rename a script
only when its make target is renamed and the script name still says how instead of what, in the same PR.

## Verification Strategy

- This plan is a proposal; it changes no behaviour.
- When built: a test reads `make help` and fails if a listed target is named after an epic or acceptance-test ID, and
  `tests/unit/test_make_targets_exist.py` (PR 3400) keeps every target's script real. Each old name still runs during
  the alias period.
