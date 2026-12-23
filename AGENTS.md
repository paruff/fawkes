# Agent Instructions — Fawkes IDP

> Instructions for any AI coding agent in this repo (CLAUDE.md, GEMINI.md, .cursorrules and
> .github/copilot-instructions.md are symlinks to this file). Only what the code can't tell you.
> **Do not modify this file without maintainer approval.**

---

## 1. What Fawkes Is

A modular GitOps Internal Developer Platform (CI/CD, observability, security, multi-cloud), also
a belt-level dojo and a **DORA metrics showcase**: its own development must model what it
teaches — small PRs, each issue doable in < 2 days of agent work, infra behind `terraform plan`.

---

## 2. How to Work

**GitOps is the source of truth.** Land infra/platform changes via PR + CI + reconciliation
(ArgoCD for `platform/`, CI-gated `terraform apply` for `infra/`). Never `kubectl apply`,
`terraform apply`, or console edits against a shared environment by hand.

**Test-first.** Write the test (for infra: the `terraform plan`/`kubeconform`/`helm template`
check) before the implementation, run it, and confirm it fails (red) for the reason you expect,
not an unrelated one. Then write the minimum to pass. Never write the test after to match the code.

**Surgical changes.** Touch only what the task needs; match existing style. If unsure or there
are several readings, ask.

**Process skills come from superpowers.** For test-first work, root-cause debugging and
verifying before claiming done, use the superpowers plugin's `test-driven-development`,
`systematic-debugging` and `verification-before-completion`. Where a skill in `.agents/skills/`
and a plugin or user-level skill cover the same task, the repo skill wins.

---

## 3. Language & Layer Map

| Directory      | Rule                                                                              |
| -------------- | --------------------------------------------------------------------------------- |
| `services/`    | Python FastAPI, **2 domain monoliths** (telemetry engine, devex service), shared code in `services/common/`. Stateless; no infra provisioning, no shell business logic. |
| `infra/`       | Terraform only. No application code.                                              |
| `platform/`    | Kubernetes/Helm declarative state. No imperative scripts; don't bypass Helm with raw manifests. |
| `scripts/`     | Call services and CLI tools. Never business logic.                                |
| `tests/`       | Never import from multiple layers in one test. Go only in `tests/terratest/`.     |
| `charts/`      | Don't override chart values in the chart itself.                                 |
| `docs/`        | MkDocs, Diataxis — no non-Diataxis content without a category decision.          |
| `templates/`   | Backstage golden paths. No team-specific values.                                  |
| `data/issues/` | Never edit by hand — use scripts.                                                 |

**Gone — ignore docs that still mention them:** Jenkins (now Tekton, `platform/apps/tekton/`),
HashiCorp Vault (now OpenBao, ADR-037), DevLake (now PromQL rules in
`platform/apps/prometheus/rules/dora.yml`, ADR-038).

---

## 4. Read Before Changing

- Planning: `docs/prd/active.md` (why) → GitHub milestones and the suite board (what and status) → `docs/ai-sdlc/release-roadmap/plan.md`.
- Reference as relevant: `docs/ARCHITECTURE.md`, `docs/API_SURFACE.md`,
  `docs/KNOWN_LIMITATIONS.md` (don't make these worse), `docs/CHANGE_IMPACT_MAP.md`,
  `docs/BACKLOG.md`, `docs/PR_STANDARD.md`, `docs/DEPLOYMENT_STRATEGY.md`.
- These docs inform judgment and can be stale; flag them for update rather than obey them.
  §5 and §6 are hard rules and win any conflict.

---

## 5. Architecture Rules — Never Violate These

### IaC (Terraform)

- Every `variable` has a `description`; no hardcoded regions, account IDs, or credentials.
- Production `module` calls reference a versioned module, not a local path.

### Helm / Kubernetes

- Environment-specific values live in overrides, not base `values.yaml`.
- No `latest` tags — pin digest or version; resource limits on every container.
- Labels: `app`, `version`, `component`, `managed-by: fawkes`.

### Python (FastAPI) Services

Prefer established PyPI packages. Type hints on all signatures. Explicit exceptions with
context, never silently discarded. No global mutable state.

### CI

- GitHub Actions: every job logs start timestamp, commit SHA, finish timestamp (DORA); sets
  `timeout-minutes`; secrets only via `${{ secrets.NAME }}`.
- Tekton tasks emit OTel spans to the collector for DORA metrics.

### Secrets (OpenBao)

External Secrets Operator creates Kubernetes Secrets from OpenBao
(`platform/apps/openbao-secrets/`). `scripts/store-secrets.sh` stores generated values;
`scripts/put-secret.sh` stores ones only a person can supply. **Never delete Secret
`openbao/openbao-unseal-key` or OpenBao's volume** — nothing else holds the stored values.

---

## 6. The PM–Agent Contract

**May do without asking:** read anything; write to `services/`, `tests/`, `docs/`, `scripts/`,
`design-system/`; run linters, tests, `terraform validate`, `helm lint`; open draft PRs.

**Must ask before:** adding a Terraform provider/module; creating or modifying ArgoCD
`Application` manifests; changing Backstage catalog descriptors; modifying `.github/workflows/`;
adding Helm chart dependencies; touching more than 5 files in one task.

**Must never:** commit secrets, keys, credentials or kubeconfig content; modify `AGENTS.md`
without maintainer instruction; delete tests (fix the code); push to `main`; merge their own
PRs; apply the `large-pr-approved` label; use `--no-verify`; use `latest` image tags.

**Always escalate to a human:** git history rewrites, security incident response. Security,
RBAC and infra changes always need human approval.

---

## 7. Coding Standards

Linters run via `pre-commit run --all-files` / `make lint`. Beyond them:

- Python: pin exact versions (`==`) in requirements files (ADR-034).
- Bash: `set -euo pipefail`; no hardcoded paths.
- Never swallow an error in a check, validator or test without logging what broke.
- Stage explicit paths. Never `git commit -a` or `git add -A`: the working tree often holds someone else's
  uncommitted edits.
- **Commits:** every commit (not just the PR title) must match `type(scope): description`,
  type in `feat fix docs style refactor test chore ci perf build revert`, description 1–72 chars.
  One bad commit fails `ci-commit-lint.yml`. Detail goes in the body.

---

## 8. PRs and Gates

- Fill in `.github/PULL_REQUEST_TEMPLATE.md`; declare which parts were AI-generated.
- PRs over 400 lines are blocked by CI unless a human applies `large-pr-approved`.
- `infra/` changes need a second human reviewer. New Helm chart versions need `helm lint` +
  `helm template` output in the PR.
- No phase-completion claim (e.g. 🟢 in `docs/BACKLOG.md`) without a linked verification
  artifact, such as a `golden-path-verification` workflow run. A new phase opens only when that
  verification is genuinely green, not when PRs are merged (`docs/elite-engineering-bridge-plan.md`).

---

## 9. Workflow: Board, Gates, Review

- Code PRs after a plan PR edit that feature's existing `plan.md` batch row (the artifact-chain
  gate needs a plan with a Verification Strategy in the diff); they don't add a second plan.
- UI changes: read `DESIGN.md` first. Reviewing a PR: apply `REVIEW.md`.
- Status lives only on [the suite board](https://github.com/orgs/uFawkes/projects/1): no status labels,
  no ✅ in plans. Routing labels say who does the work, not its state. Work traces to
  `docs/ai-sdlc/<feature>/` intent → spec → plan; plans link issues, never list tasks. Rules:
  [the board rules](https://github.com/paruff/uFawkes.dev/blob/main/docs/ai-sdlc/suite-release/plan.md#the-board-statuses-gates-and-moves).

```bash
# 1. Next item for an agent (label: the routing label you run as, claude-code or opencode)
gh project item-list 1 --owner uFawkes --limit 300 --query 'status:"Ready for agent" is:open label:opencode' \
  --format json --jq '.items | sort_by(.priority // "P9", .content.number) | .[:1][] | "\(.content.repository)#\(.content.number) \(.title)"'
# 2. Waiting on a human, and which gate each waits on
gh project item-list 1 --owner uFawkes --limit 300 --query 'status:"Needs human" is:open' \
  --format json --jq '.items[] | "\(.gate // "-")\t\(.content.repository)#\(.content.number) \(.title)"'
# Move: "In Progress" before you start; "Needs human" plus Gate "PR review" when the PR is up
gh project item-edit 1 --owner uFawkes --url <issue url> --field Status --value "In Progress"
```

---

## 10. Design and Brand

Fawkes shares one design reference with the uFawkes suite, owned by uFawkes.dev:
[DESIGN.md](https://github.com/paruff/uFawkes.dev/blob/main/DESIGN.md) and tokens at
<https://ufawkes.dev/design/tokens.json>. This repo's [`DESIGN.md`](DESIGN.md) applies it here
(suite decision D11). Change a token in uFawkes.dev first; propose missing values there, not locally.

- Links, focus rings and secondary buttons: Indigo `#4f46e5`. Primary button: Flame `#f06300`
  with a Night `#061723` label (5.62:1).
- Orange is for marks, large graphics and the primary button fill, never text. Green means
  pass or live, never decoration.
- Text must meet 4.5:1 contrast (`#16a34a` on white is 3.30:1 and fails).
