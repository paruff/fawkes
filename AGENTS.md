# Agent Instructions — Fawkes IDP

> Universal instructions for any AI coding agent working in this repository.
> Fawkes is a polyglot platform. Read the **Language & Layer Map** before touching any file.
> **Do not modify this file without maintainer approval.**

---

## 1. What Fawkes Is

Fawkes is a modular GitOps Internal Developer Platform combining CI/CD, observability,
security, and multi-cloud provisioning. It is also a **learning platform** (belt-level dojo)
and a **DORA metrics showcase**. The development process itself must exemplify what the
platform teaches.

**Repository:** github.com/paruff/fawkes

---

## 2. How to Work — Behavioral Guidelines

These bias toward caution over speed. Use judgment on trivial tasks.

**Think before coding.** State assumptions explicitly; if uncertain, ask instead of guessing.
If multiple interpretations exist, present them rather than picking silently. If a simpler
approach exists, say so — push back when warranted.

**Simplicity first.** Minimum code that solves the problem. No speculative features,
no unrequested abstractions or configurability, no error handling for impossible scenarios.
If it could be a third of the size, rewrite it.

**Surgical changes.** Touch only what the task requires. Don't "improve" adjacent code,
comments, or formatting. Match existing style even if you'd do it differently. Remove
imports/variables your change orphaned; leave pre-existing dead code alone (mention it,
don't delete it). Every changed line should trace to the request.

**GitOps is the source of truth.** Desired state lives in Git, not in a cluster or cloud
console. Land infra/platform changes via PR + CI + automated reconciliation (ArgoCD for
`platform/`, CI-gated `terraform apply` for `infra/`) — never `kubectl apply`, `terraform
apply`, or console edits against a shared environment by hand.

**Goal-driven execution, test-first.** Turn tasks into verifiable goals: before writing
implementation code or config, write the test (or, for infra, the `terraform plan`/
`kubeconform`/`helm template` check) that captures the intent — a bug's reproduction, a new
function's contract, a config's expected effect. Run it and confirm it actually fails (red)
for the reason you expect, not for an unrelated reason (missing import, typo) — a red that
fails wrong proves nothing. Only then write the minimum code to pass (green). Never write
the test after the implementation to match what it already does. For multi-step work, state
a brief plan with a red/green verification check per step, then loop to green independently.
See §7 below for the per-language test command to run.

---

## 3. The Polyglot Language & Layer Map

Read this before touching any file. Each area of the repo has a primary language and rules.

| Directory                 | Language         | What Lives Here                                     | Do Not                                                   |
| ------------------------- | ---------------- | ----------------------------------------------------- | --------------------------------------------------------- |
| `services/`               | Python (FastAPI) | **2 domain monoliths** (telemetry engine, devex service) | Embed shell business logic here — use `scripts/` instead |
| `infra/`                  | HCL (Terraform)  | Cloud provisioning, IaC modules                     | Hardcode cloud credentials or region defaults            |
| `platform/`               | YAML + Helm      | Kubernetes manifests, ArgoCD apps, Backstage config | Bypass Helm templating with raw manifests                |
| `scripts/`                | Bash / Python    | Automation helpers, `ignite.sh`, dev tooling        | Put business logic here — scripts call services          |
| `design-system/`          | CSS / JS         | UI components for platform web interfaces           | Mix with backend logic                                   |
| `tests/`                  | Python / Go      | Unit, integration, pytest/bats/terratest            | Delete failing tests to make CI pass                     |
| `charts/`                 | Helm / YAML      | Helm chart definitions                              | Override chart values in the chart itself                |
| `docs/`                   | Markdown         | MkDocs site (Diataxis)                              | Add non-Diataxis content without a category decision     |
| `templates/`              | YAML / Devfile   | Golden path templates for Backstage                 | Hardcode team-specific values                            |
| `data/issues/`            | JSON / CSV       | Issue data for import                               | Edit manually — use scripts                              |

---

## 4. Context Files — Read Before Generating Any Code

Priority 2-5 is the planning cascade (years → months → weeks → today) — each links to the tier above and below it in its own "How This Connects" table. Priority 6+ is cross-cutting reference, read as relevant to the specific change.

| Priority | File                              | What You Learn                                                          |
| -------- | ---------------------------------- | ------------------------------------------------------------------------- |
| 1        | `AGENTS.md` (this file)           | Language map, boundaries, PM contract                                   |
| 2        | `VISION.md`                       | North star, core principles, current-stage non-goals, riskiest assumption |
| 3        | `MILESTONES.md`                   | Which phase we're in, release gates, milestone-to-vision traceability   |
| 4        | `EXECUTION_QUEUE.md`              | This week's priority-ordered work (P0-P3), scope-drift protection       |
| 5        | `plan-for-the-day.md`             | Today's single goal, target issues, TDD protocol, retrospective        |
| 6        | `docs/ARCHITECTURE.md`            | Component relationships, allowed dependencies                           |
| 7        | `docs/API_SURFACE.md`             | Public interfaces across services (this repo's contracts reference)    |
| 8        | `docs/KNOWN_LIMITATIONS.md`       | Known issues — do not make these worse                                  |
| 9        | `docs/CHANGE_IMPACT_MAP.md`       | Which files break when a component changes                              |
| 10       | `docs/BACKLOG.md`                 | Triaged backlog — value/effort scores, agent assignments, MVP wave plan |
| 11       | `docs/PR_STANDARD.md`             | Conventional Commits, branch naming, CI requirements, PR body rules     |
| 12       | `docs/DEPLOYMENT_STRATEGY.md`     | Current deploy model, target progressive delivery, rollback protocol    |

Feature-specific, read only when working on that feature: `docs/product/discovery-draft.md` and `docs/product/spec.md` (currently scoped to the Phase 5 self-measurement work, issue #2081 — not a universal read).

**Hard rules vs. docs-based guidance:** §5 (Architecture Rules) and §6's "Must Ask Before"/"Must Never" lists are non-negotiable — never delegated to judgment, regardless of what any doc above suggests. Everything else in this table (including `VISION.md`'s principles and `MILESTONES.md`/`EXECUTION_QUEUE.md`'s priorities) is context meant to *inform* judgment on priority, scope, and approach — it can be wrong or stale, and disagreeing with a doc is a reason to flag it for update, not a violation. If a doc ever conflicts with §5/§6, §5/§6 wins.

---

## 5. Architecture Rules — Never Violate These

### Platform Boundaries

```
services/     → Stateless Python (FastAPI) — 2 domain monoliths (telemetry engine, devex service). No direct infra provisioning.
infra/        → Terraform only. No application code. No shell business logic.
platform/     → Kubernetes/Helm declarative state. No imperative scripts.
scripts/      → Call services and CLI tools. Never contain business logic.
tests/        → Test the above layers. Never import from multiple layers in one test.
```

### IaC (Terraform)

- Every `variable` has a `description`; no hardcoded regions, account IDs, or credentials
- `module` calls reference a versioned module, not a local path, in production
- `terraform plan` must pass in CI before any `apply`

### Helm / Kubernetes

- Environment-specific values live in overrides, not base `values.yaml`
- No `latest` image tags — pin digest or version; resource limits required on every container
- Labels must include: `app`, `version`, `component`, `managed-by: fawkes`

### Python (FastAPI) Services

> Go is not used in `services/` — only in `tests/terratest/` for infra tests.

Services are organized as **2 domain monoliths** (`fawkes-telemetry-engine`, `fawkes-devex-service`), not microservices. Shared code lives in `services/common/`.

Prefer established PyPI packages over reinventing. Type hints on all signatures.
Explicit exceptions with context, never silently discarded. No global mutable state.

### CI / GitHub Actions

Every job logs start timestamp, commit SHA, finish timestamp (DORA logging).
Secrets via `${{ secrets.NAME }}` only. Matrix builds where applicable.
Jobs must set `timeout-minutes`.

### Tekton CI (In-Cluster)

All CI pipelines run as Tekton PipelineRuns in-cluster (no Jenkins). Pipeline definitions live in `platform/apps/tekton/`. Tasks emit OTel spans to the collector for DORA metrics.

### Secrets Management (OpenBao)

OpenBao (MPL-2.0) holds the platform's secrets ([ADR-037](docs/adr/ADR-037%20openbao-secrets-management.md)); HashiCorp Vault is gone. External Secrets Operator creates the Kubernetes Secrets from it (`platform/apps/openbao-secrets/`). `scripts/store-secrets.sh` stores generated values; `scripts/put-secret.sh` puts the ones only a person can supply. Never delete Secret `openbao/openbao-unseal-key` or OpenBao's volume: nothing else holds the stored values. No hardcoded credentials in Git or CI.

### Native DORA Metrics (PromQL)

All 5 DORA keys computed natively in Prometheus via recording rules (`platform/apps/prometheus/rules/dora.yml`). DevLake is optional (historical analytics only). No DevLake ETL required for DORA dashboards.

---

## 6. The PM–Agent Contract

### May Do Without Asking

Read any file. Write to `services/`, `tests/`, `docs/`, `scripts/`, `design-system/`.
Run linters, formatters, test suites, `terraform validate`, `helm lint`.
Open draft PRs, add comments, update docstrings.

### Must Ask Before

Adding a Terraform provider/module. Creating or modifying ArgoCD `Application` manifests.
Changing Backstage catalog descriptors. Modifying `.github/workflows/`. Adding Helm chart
dependencies. Touching more than 5 files in one task.

### Must Never

Commit secrets, API keys, cloud credentials, or kubeconfig content. Modify `AGENTS.md`
without maintainer instruction. Delete tests — fix the code instead. Push to `main`
directly. Merge their own PRs. Apply the `large-pr-approved` label (humans only).
Bypass pre-commit hooks with `--no-verify`. Use `latest` image tags.

---

## 7. Coding Standards by Language

| Language        | Required checks                              | Notes                                                                 |
| ---------------- | --------------------------------------------- | ----------------------------------------------------------------------- |
| Go               | `gofmt`, `golangci-lint`                     | Table-driven tests; lowercase error strings, no trailing punctuation |
| Terraform (HCL) | `tflint`, `terraform fmt`, `tfsec`           | Module outputs documented; one resource type per file where practical |
| Helm / YAML     | `helm lint`, `yamllint`                      |                                                                       |
| Python          | `ruff`, `black`, `pytest`                    | Type hints on new functions; pin exact versions (`==`) in requirements files — see ADR-034 |
| Bash            | `shellcheck`                                 | `set -euo pipefail` at the top; no hardcoded paths                   |

Across all languages: never swallow an exception/error in a check, validator, or test assertion without logging what broke — a silently-caught failure is indistinguishable from a check that never ran, and hides real bugs indefinitely.

Conventional commits throughout: `feat(scope):`, `fix(scope):`, `test(scope):`.
Enforced by CI (`.github/workflows/ci-commit-lint.yml`) on every commit in a
PR, not just the PR title — a PR with one bad commit message fails the check
even if every other commit is fine. Exact rule: the first line must match
`type(scope): description`, where `type` is one of `feat fix docs style
refactor test chore ci perf build revert`, `(scope)` is optional, and
`description` is 1–72 characters. Put detail in the commit body, not the
subject — a subject over 72 chars fails CI regardless of how accurate it is.

---

## 8. PR Requirements

Every PR includes: what it does (one sentence), which layer(s) it touches, tests
added/updated, linters passing locally, judgment calls flagged for human review,
`make lint` output.

---

## 9. Instability Safeguards

- PR size > 400 lines → CI blocks; override needs `large-pr-approved` label from a human
- `infra/` changes require a second human reviewer
- New Helm chart versions require `helm lint` + `helm template` output in the PR
- Rework rate > 10% → stop adding features, fix the instructions instead
- No phase-completion claim in `docs/BACKLOG.md` without a linked verification artifact (a `golden-path-verification` workflow run, or equivalent live evidence) — a status cell claiming 🟢 on a hand-typed assertion alone is exactly the drift pattern `docs/elite-engineering-bridge-plan.md` was written to stop
- A new phase doesn't open until the previous phase's verification loop (`docs/PLATFORM_STATUS.md`, generated by the `golden-path-verification` workflow) shows genuinely green — not just "PRs merged" (`docs/elite-engineering-bridge-plan.md` Phase 4's phase-gate rule)

### Deployment Gates

- Every PR targeting `main` must pass `paruff/ufawkespipe/.github/workflows/reusable-main-ci-guard.yml@v2.0.1` (more reusable workflows from `paruff/ufawkespipe` may be added as the deployment lifecycle matures)
- Post-deployment verification and auto-rollback on failure are targets, not yet built — see `docs/DEPLOYMENT_STRATEGY.md`
- Every CI/CD job logs `job-start`/`job-finish` with workflow, job, and SHA for DORA traceability

---

## 10. Fawkes-Specific Principles

Fawkes **is** a DORA platform — its own development must model what it teaches:

1. Prefer many small PRs over large batched ones (deployment frequency)
2. Every issue completable in < 2 days of agent work (lead time)
3. All infra changes behind `terraform plan` in CI (change failure rate)
4. Runbooks in `docs/runbooks/` tested quarterly (MTTR)
5. Rework rate tracked weekly in `docs/METRICS.md` (`scripts/weekly-metrics.sh`)
6. Frictionless tooling and paved paths are the biggest AI-effectiveness multiplier (DORA 2025)
7. AI amplifies existing practices — a weak foundation gets worse faster, not better

---

## 11. Task Routing & Supportive Resources

Most tasks (bug fixes, refactors, docs, YAML, Terraform, tests, mechanical edits) need no
special handling beyond the rules already in this file. A few task types benefit from
dedicated reference material before starting:

| Task type                                                    | Where to look                                    |
| -------------------------------------------------------------- | --------------------------------------------------- |
| PromQL/alert rules, OTEL `gen_ai.*` spans, Grafana dashboards | `docs/PROMPT_LIBRARY.md`, `docs/observability/`  |
| Terraform module design, IaC security posture                | `docs/ARCHITECTURE.md`, `.github/instructions/`  |
| Auth, RBAC, secrets, or any infra-touching change             | Security-sensitive by default — see §12          |

**Always escalate to a human, regardless of agent:** git history rewrites, sprint retros,
security incident response.

Every issue assigned to an agent should state: task type, files to edit, reference file
(if any), what not to do, and measurable acceptance criteria — this drives rework rate far
more than which agent runs it.

If rework rate for a task type exceeds 20% after 5 PRs: first improve the issue body
(file targets, constraints, reference files); only escalate to a human reviewer or a
different agent if that doesn't help.

---

## 12. AI Trust & Verify

The DORA AI Capabilities Model names seven capabilities that determine whether AI
accelerates or destabilizes delivery: clear and communicated AI stance, healthy data
ecosystems, AI-accessible internal data, strong version control practices, working in
small batches, user-centric focus, and quality internal platforms. Fawkes implements
these via this file, type hints + structured logs, `docs/API_SURFACE.md`, the 400-line
PR gate, golden-path templates, and CI — see `docs/research/dora/README.md` for the
full capability-by-capability gap analysis.

Follow **Read → Run → Review** for all AI-generated code:

1. **Read** the existing module/test before writing — never invent function names or paths
2. **Run** tests and confirm they pass before opening a PR
3. **Review** — security, RBAC, and infra changes always need human approval
4. **Declare** which sections of a PR were AI-generated or AI-reviewed

A module is "AI-ready" when it has type hints, docstrings, green tests, single
responsibility, contextual error messages, and BDD coverage. Note gaps as TODO issues.

---

## 13. See Also

- `.agents/agents/` — specialist agent profiles
- `.github/instructions/` — path-scoped instruction files by language
- `docs/BACKLOG.md` — triaged backlog with value/effort scores, agent assignments, MVP wave plan
- `docs/GOLDEN_PATH.md` — standard feature development workflow (also in docs site)
- `docs/PROMPT_LIBRARY.md` — tested prompt templates for every repeating task

## Design and brand

Fawkes and the uFawkes suite share one design reference, owned by
uFawkes.dev: [DESIGN.md](https://github.com/paruff/uFawkes.dev/blob/main/DESIGN.md) and the machine-readable tokens at
<https://ufawkes.dev/design/tokens.json>. Read it before changing colours, logos, fonts or UI copy in this
repo. This repo's own [`DESIGN.md`](DESIGN.md) applies it here, in the same
format (suite decision D11); change a token in uFawkes.dev first.

- Links, focus rings and secondary buttons are Indigo `#4f46e5`. The primary
  button is Flame `#f06300` with a Night `#061723` label (5.62:1).
- Orange (Flame) is for marks, large graphics and the primary button fill,
  never for text. Green means pass or live, never decoration.
- Text must meet 4.5:1 contrast. `#16a34a` on white is 3.30:1 and fails.
- If this repo needs a value the reference does not have, propose it in
  uFawkes.dev rather than adding a local one.

## 14. Workflow: board, gates, review

- UI changes: read DESIGN.md first (tokens, components, do and don't)
- Reviewing a PR: apply REVIEW.md (what is Important, verification, validation, security)

Status lives only on [Project #7](https://github.com/users/paruff/projects/7):
no status labels, no ✅ in plans. Routing labels say who does the work, not its
state. Work traces to `docs/ai-sdlc/<feature>/` intent → spec → plan; plans link
issues, never list tasks. Statuses, Gate, lifecycle and owner decisions:
[the board rules](https://github.com/paruff/uFawkes.dev/blob/main/docs/ai-sdlc/suite-release/plan.md#the-board-statuses-gates-and-moves).

```bash
# 1. Next item for an agent (label: the routing label you run as, claude-code or opencode)
gh project item-list 7 --owner paruff --limit 300 --query 'status:"Ready for agent" is:open label:opencode' \
  --format json --jq '.items | sort_by(.priority // "P9", .content.number) | .[:1][] | "\(.content.repository)#\(.content.number) \(.title)"'
# 2. Waiting on a human, and which gate each waits on
gh project item-list 7 --owner paruff --limit 300 --query 'status:"Needs human" is:open' \
  --format json --jq '.items[] | "\(.gate // "-")\t\(.content.repository)#\(.content.number) \(.title)"'
# Move: "In Progress" before you start; "Needs human" plus Gate "PR review" when the PR is up
gh project item-edit 7 --owner paruff --url <issue url> --field Status --value "In Progress"
```
