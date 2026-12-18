# Audit Remediation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Close the 20 findings of the 2026-12-18 repository audit, riskiest first, with one small PR per task.

**Architecture:** Phases ordered by cost of delay: CI/runner exposure → cluster data-loss → service bugs → lean cleanup. Every task is a TDD cycle: write the regression check, watch it fail, make the smallest fix, watch it pass, commit. Tasks touching `.github/workflows/`, ArgoCD Applications, RBAC or `infra/` need maintainer approval before the first commit (AGENTS.md §6).

**Tech Stack:** GitHub Actions, ArgoCD, Kyverno, OpenBao, FastAPI/pytest, bats, shellcheck/actionlint via pre-commit.

**Spec:** the 2026-12-18 audit report (20 findings, delivered in chat; each task names its finding number).

## Verification Strategy

Every task is a TDD cycle: the regression check is written first and watched RED against the unfixed tree, then the minimal fix turns it GREEN. Per-task evidence (branch `fix/audit-remediation`):

| Task | Acceptance criterion | Verification | Result |
| --- | --- | --- | --- |
| 1–3 | No self-hosted runner reachable from a fork PR; kubeconfigs private; apply serialized | `pytest tests/unit/test_workflow_hardening.py`, actionlint | RED on base (named the PR-reachable workflows), GREEN; actionlint clean on the split |
| 4 | OpenBao Application never auto-pruned | `pytest tests/unit/test_openbao_application.py` | RED→GREEN |
| 5 | `fawkes` namespace not exempt from generated default-deny NP | `pytest tests/unit/test_network_policy_generator.py` | RED→GREEN |
| 6 | Reconcile CronJob has its own read-only identity | `pytest tests/unit/test_bootstrap_reconcile_rbac.py` (manifest assertions + job script driven with a stub kubectl) | RED→GREEN; every job kubectl call traced against the Role rules |
| 7, 10, 12 | Failed posts raise; sha256-only signatures; one LLM call per file | ai-code-review suite: `uv run --no-project --python 3.13 --with-requirements requirements.txt --with-requirements requirements-dev.txt --with pytest-cov python -m pytest tests/unit` (from `services/ai-code-review`) | 36 passed; each fix RED→GREEN |
| 9 | No `role: anonymous` permissions | `pytest tests/unit/test_data_api_rbac.py` | RED (named `stages`, `final_entities`)→GREEN |
| 11 | Generated secret writes are create-only | `bats tests/bats/unit/test_store_secrets_create_only.bats` + race-branch tests in `test_store_secrets.bats` | GREEN (stub repaired per review C3) |
| 13 | Failing plane checks still write their report | `bats tests/bats/unit/test_golden_path_reports.bats` | RED verified on base `8b59325`, GREEN on branch; cluster-independent per review I2 |
| 14, 16, 17 | Duplicates/dead files/unusable pins gone | zero-reference greps; for 17: `uv` install of each service's requirements and full service pytest runs | insights 43, experimentation 70, vsm 31 passed after removal; app imports verified runtime-only |
| 19 | Strict-mode validators run to completion | `pytest tests/unit/test_script_safety.py` (smoke-runs the five leaf validators, the epic-3 parent with stub failing children, and the runner with markerless stub suites) | 7 passed; RED→GREEN including review C1/C2 |
| Review round | All Critical/Important findings resolved | full `pytest tests/unit`, the three bats files, actionlint, semgrep (pre-push SAST), pre-commit on every changed file | 1142 passed, 0 failed; pre-push hooks green |

Deferred by design: Tasks 15/20a/20b (decision points and an approval gate, see Deferred section). Post-merge cluster checks the plan schedules: ArgoCD sync of the OpenBao/NetworkPolicy/RBAC changes, an app-traffic smoke test after the `fawkes` default-deny generation, and the first reconcile-CronJob run.

## Global Constraints

- Test-first: the check fails for the expected reason before the fix (AGENTS.md §2).
- Commits: `type(scope): description`, 1–72 chars, every commit (CI enforces).
- PRs under 400 lines; one task = one PR unless stated. `infra/` and security/RBAC changes need a second human reviewer.
- **Ask before:** modifying `.github/workflows/` (Tasks 1, 2, 3, 20b), ArgoCD Application manifests (Task 4), touching more than 5 files in one task (Task 19 is flagged).
- Never `latest` tags; Python pins stay exact (`==`); no new dependencies in this plan.
- No phase-completion claim without a verification artifact (AGENTS.md §8).
- Board: open one issue per phase (labels `type-*`, routing `opencode`), move to In Progress when starting, to "Needs human" + Gate "PR review" when the PR is up.

## Review Focus

1. A fork PR must never execute on the self-hosted runner — assert no `pull_request` trigger on any self-hosted workflow (Task 1).
2. Cluster credentials on disk must not be readable by other local users or later jobs (Task 2).
3. A failed gate check must still produce its report; "no data" is not a pass (Task 13).
4. A failed GitHub post must count as `status="error"`, never success (Task 7).
5. Two concurrent secret-store runs must never overwrite a value that exists (Task 11).

---

## Phase 0 — Prerequisite (no PR)

### Task 0: Install the git hooks

**Files:** none (local git config).

- [ ] **Step 1: Install every hook type declared in `.pre-commit-config.yaml`**

Run: `pre-commit install`
Expected: installs pre-commit, commit-msg, pre-push, post-checkout, post-merge (the config sets `default_install_hook_types`).

- [ ] **Step 2: Verify**

Run: `pre-commit run --all-files`
Expected: all hooks pass. If a hook fails, fix the reported file before Task 1.

---

## Phase A — CI/runner exposure (approval required)

### Task 1: Self-hosted workflows never run on pull_request (finding 1)

**Files:**
- Create: `tests/unit/test_workflow_hardening.py`
- Modify: `.github/workflows/detect-bootstrap-drift.yml:33-36`

**Interfaces:**
- Produces: `test_self_hosted_workflows_have_no_pull_request_trigger()`, reused by Tasks 2–3.

- [ ] **Step 1: Write the failing test**

```python
# tests/unit/test_workflow_hardening.py
import re
from pathlib import Path

WORKFLOWS = Path(".github/workflows")


def _texts() -> dict[str, str]:
    return {p.name: p.read_text() for p in WORKFLOWS.glob("*.yml")}


def test_self_hosted_workflows_have_no_pull_request_trigger() -> None:
    offenders = [
        name
        for name, text in _texts().items()
        if "self-hosted" in text and re.search(r"^\s*pull_request(_target)?:", text, re.M)
    ]
    assert offenders == [], f"fork PRs would run on a self-hosted runner: {offenders}"
```

- [ ] **Step 2: Run it, expect failure**

Run: `pytest tests/unit/test_workflow_hardening.py -v`
Expected: FAIL naming `detect-bootstrap-drift.yml`.

- [ ] **Step 3: Delete the `pull_request:` trigger** from `detect-bootstrap-drift.yml` (keep `schedule`, `workflow_dispatch`, `push`). Confirm the job body does not depend on PR context.

- [ ] **Step 4: Run test + actionlint**

Run: `pytest tests/unit/test_workflow_hardening.py -v && pre-commit run actionlint --files .github/workflows/detect-bootstrap-drift.yml`
Expected: PASS both.

- [ ] **Step 5: Commit**

```bash
git add tests/unit/test_workflow_hardening.py .github/workflows/detect-bootstrap-drift.yml
git commit -m "ci(security): stop self-hosted runner on pull_request"
```

### Task 2: Kubeconfig writes are private (finding 2)

**Files:**
- Modify: `tests/unit/test_workflow_hardening.py` (append test)
- Modify: `.github/workflows/golden-path-verification.yml:80`, `golden-path-acceptance-tests.yml:63-67`, `detect-bootstrap-drift.yml:65-66`

- [ ] **Step 1: Append the failing test**

```python
def test_kubeconfig_writes_are_private() -> None:
    offenders = [
        name
        for name, text in _texts().items()
        if re.search(r'>\s*"?\$HOME/\.kube/config"?', text) and "umask 077" not in text
    ]
    assert offenders == [], f"kubeconfig written world-readable: {offenders}"
```

- [ ] **Step 2: Run it, expect failure** — Run: `pytest tests/unit/test_workflow_hardening.py -v` — FAIL naming the three workflows.

- [ ] **Step 3: Add `umask 077`** as the first line of each `run:` block that writes the kubeconfig.

- [ ] **Step 4: Verify** — Run the test + `pre-commit run actionlint --files <the three files>` — PASS.

- [ ] **Step 5: Commit** — `ci(security): make runner kubeconfig private`

### Task 3: Terraform apply is serialized (finding 3)

**Files:**
- Modify: `tests/unit/test_workflow_hardening.py` (append test)
- Modify: `.github/workflows/terraform-apply.yml` (workflow level, near `on:`)

- [ ] **Step 1: Append the failing test**

```python
from pathlib import Path


def test_terraform_apply_is_serialized() -> None:
    text = Path(".github/workflows/terraform-apply.yml").read_text()
    assert "concurrency:" in text, "a stale plan can apply after a newer merge"
```

- [ ] **Step 2: Run, expect FAIL.**

- [ ] **Step 3: Add** `concurrency: { group: terraform-apply, cancel-in-progress: false }` at workflow level.

- [ ] **Step 4: Verify** — test + actionlint — PASS.

- [ ] **Step 5: Commit** — `ci(terraform): serialize apply so stale plans cannot run`

---

## Phase B — Cluster data-loss and RBAC (approval required)

### Task 4: OpenBao is never auto-pruned (finding 4)

**Files:**
- Create: `tests/unit/test_openbao_application.py`
- Modify: `platform/apps/openbao/openbao-application.yaml:181-184`

- [ ] **Step 1: Write the failing test**

```python
import yaml
from pathlib import Path


def test_openbao_prune_disabled() -> None:
    app = yaml.safe_load(Path("platform/apps/openbao/openbao-application.yaml").read_text())
    assert app["spec"]["syncPolicy"]["automated"]["prune"] is False
    assert app["spec"]["syncPolicy"]["automated"]["selfHeal"] is True
```

- [ ] **Step 2: Run, expect FAIL** (`prune is True`).

- [ ] **Step 3: Set `prune: false`** in that Application only.

- [ ] **Step 4: Verify** — `pytest tests/unit/test_openbao_application.py -v` + `make lint-platform` — PASS.

- [ ] **Step 5: Commit** — `fix(openbao): disable automated prune on the secrets store`

### Task 5: Main namespace gets a default-deny NetworkPolicy (finding 5)

**Files:**
- Create: `tests/unit/test_network_policy_generator.py`
- Modify: `platform/policies/generation-policies.yaml:56-67`

- [ ] **Step 1: Write the failing test**

```python
import yaml
from pathlib import Path


def test_generated_network_policy_covers_app_namespaces() -> None:
    policies = yaml.safe_load_all(Path("platform/policies/generation-policies.yaml").read_text())
    rule = next(p for p in policies if p["metadata"]["name"] == "generate-default-network-policy")
    names = rule["spec"]["exclude"]["any"][0]["resources"]["names"]
    assert "fawkes" not in names, "the main app namespace must not be exempt"
    assert "vault" not in names, "Vault was replaced by OpenBao (ADR-037)"
```

- [ ] **Step 2: Run, expect FAIL.**

- [ ] **Step 3: Remove `fawkes` and rename `vault` → `openbao`** in the exclude list. After merge, confirm app traffic still flows in the dev cluster (ArgoCD sync + smoke).

- [ ] **Step 4: Verify** — test + `make test-policies` — PASS.

- [ ] **Step 5: Commit** — `fix(networking): generate default-deny policy in fawkes namespace`

### Task 6: Drift CronJob gets its own read-only identity (finding 6)

**Files:**
- Create: `tests/unit/test_bootstrap_reconcile_rbac.py`
- Modify: `platform/bootstrap/reconcile-bootstrap-job.yaml:46` (+ ServiceAccount, Role, RoleBinding)

- [ ] **Step 1: Write the failing test**

```python
import yaml
from pathlib import Path


def test_reconcile_job_uses_dedicated_sa() -> None:
    docs = [d for d in yaml.safe_load_all(Path("platform/bootstrap/reconcile-bootstrap-job.yaml").read_text()) if d]
    cron = next(d for d in docs if d["kind"] == "CronJob")
    sa = cron["spec"]["jobTemplate"]["spec"]["template"]["spec"]["serviceAccountName"]
    assert sa == "reconcile-bootstrap", "must not borrow the application controller"
    role = next(d for d in docs if d["kind"] == "Role")
    verbs = {v for r in role["rules"] for v in r["verbs"]}
    assert verbs <= {"get", "list", "watch"}
```

- [ ] **Step 2: Run, expect FAIL.**

- [ ] **Step 3: Add** ServiceAccount `reconcile-bootstrap`, a Role (`applications` get/list/watch in `argocd`), a RoleBinding, and point the CronJob at it.

- [ ] **Step 4: Verify** — test + `make lint-platform` — PASS.

- [ ] **Step 5: Commit** — `fix(bootstrap): give drift CronJob a read-only identity`

---

## Phase C — Secrets safety

### Task 11: Secret writes are create-only (finding 11)

**Files:**
- Modify: `scripts/lib/openbao.sh` (add `bao_put_created`)
- Modify: `scripts/store-secrets.sh:44-51` (use it on the `created` path)
- Create: `tests/bats/test_store_secrets_cas.bats`

**Interfaces:**
- Produces: `bao_put_created <path> <json>` — same contract as `bao_put`, but the stored command contains `-cas=0` so an existing key is never overwritten.

- [ ] **Step 1: Write the failing test** (source the lib, stub `in_bao`/`writer_token`, assert the command contains `-cas=0`)

```bash
# tests/bats/test_store_secrets_cas.bats
setup() { source scripts/lib/openbao.sh; }
@test "created writes are create-only" {
  in_bao() { echo "$1" > "$BATS_TMPDIR/seen"; }
  writer_token() { echo token; }
  bao_put_created fawkes/x '{"a":"b"}'
  grep -q -- '-cas=0' "$BATS_TMPDIR/seen"
}
```

- [ ] **Step 2: Run, expect FAIL** — `bats tests/bats/test_store_secrets_cas.bats` — `bao_put_created: command not found`.

- [ ] **Step 3: Implement** `bao_put_created` (copy of `bao_put` with `-cas=0` appended to `bao kv put`) and call it from `store()`'s `created` branch. On CAS failure (exit non-zero), re-read and print `keep` (already-stored case).

- [ ] **Step 4: Verify** — bats test passes; `shellcheck scripts/lib/openbao.sh scripts/store-secrets.sh` clean.

- [ ] **Step 5: Commit** — `fix(secrets): make generated secret writes create-only`

---

## Phase D — Service bugs (no approval)

### Task 7: Failed GitHub posts count as errors (finding 7)

**Files:**
- Modify: `services/ai-code-review/tests/unit/test_reviewer.py` (append)
- Modify: `services/ai-code-review/app/reviewer.py:354-359`

- [ ] **Step 1: Write the failing test** — stub `http_client.post` returning status 500; assert `pytest.raises(httpx.HTTPStatusError)` from `await engine._post_review_to_github("o/r", 1, [])`.

- [ ] **Step 2: Run, expect FAIL** (no exception today) — `pytest services/ai-code-review/tests/unit/test_reviewer.py -v`.

- [ ] **Step 3: Add `response.raise_for_status()`** after the post; keep the log line. The caller's existing `except` already records `status="error"`.

- [ ] **Step 4: Verify** — the new test and the whole file pass.

- [ ] **Step 5: Commit** — `fix(ai-code-review): report failed GitHub posts as errors`

### Task 10: Reject non-SHA256 webhook signatures (finding 10)

**Files:**
- Modify: `services/ai-code-review/tests/unit/test_main.py` (append)
- Modify: `services/ai-code-review/app/main.py:195-199`

- [ ] **Step 1: Write the failing test** — sign a body with SHA-1 and send it as `X-Hub-Signature-256: sha1=<hmac>`; expect 401.

- [ ] **Step 2: Run, expect FAIL** (currently 202).

- [ ] **Step 3: Replace the fallback** with `if hash_algorithm != "sha256": return False`.

- [ ] **Step 4: Verify** — file passes.

- [ ] **Step 5: Commit** — `fix(ai-code-review): accept only sha256 webhook signatures`

### Task 12: One LLM call per file, not five (finding 12)

**Files:**
- Modify: `services/ai-code-review/tests/unit/test_reviewer.py` (append)
- Modify: `services/ai-code-review/app/reviewer.py:175-196` (loop) and `:212-228` (prompt)

- [ ] **Step 1: Write the failing test** — 2 files, stub post; assert `post.await_count == 2`.

- [ ] **Step 2: Run, expect FAIL** (`== 10`).

- [ ] **Step 3: Change the prompt** to ask for all categories at once (each item gains `"category"`), parse with `item.get("category", "best_practices")`, and drop the inner category loop. Keep `MAX_FILES_TO_REVIEW` and the per-category metric labels.

- [ ] **Step 4: Verify** — file passes.

- [ ] **Step 5: Commit** — `perf(ai-code-review): one LLM call per file`

### Task 9: Data API RBAC drops anonymous reads (finding 9)

**Files:**
- Create: `tests/unit/test_data_api_rbac.py`
- Modify: `services/data-api/rbac/permissions.yaml` (2 `role: anonymous` blocks: `stages`, `final_entities`)

- [ ] **Step 1: Write the failing test**

```python
import yaml
from pathlib import Path


def test_no_anonymous_permissions() -> None:
    entries = yaml.safe_load_all(Path("services/data-api/rbac/permissions.yaml").read_text())
    anonymous = [e for e in entries if e and e.get("role") == "anonymous"]
    assert anonymous == [], f"anonymous access granted on: {[e['table']['name'] for e in anonymous]}"
```

- [ ] **Step 2: Run, expect FAIL** naming `stages` and `final_entities`.

- [ ] **Step 3: Delete both anonymous blocks.** If public read is genuinely wanted, record it in the file header instead.

- [ ] **Step 4: Verify** — test passes.

- [ ] **Step 5: Commit** — `fix(data-api): remove anonymous table access`

### Task 13: Gate checks still write their report when they fail (finding 13)

**Files:**
- Modify: `scripts/validate-golden-path-gitops.sh:270-272`, `validate-golden-path-observability.sh:266-270`, `validate-golden-path-security.sh:269-276`, `validate-golden-path-resources.sh:219-231`
- Create: `tests/bats/test_golden_path_reports.bats`

- [ ] **Step 1: Write the failing test** — source the script (they support it), override the first check to `return 1`, run `main`, assert exit 1 **and** a report file exists under `reports/`.

- [ ] **Step 2: Run, expect FAIL** for gitops and observability (no report).

- [ ] **Step 3: Wrap every bare check call** with `check_x || { generate_report; print_summary; exit 1; }` (the pattern `check_cluster_access` already uses).

- [ ] **Step 4: Verify** — bats passes; `shellcheck` clean.

- [ ] **Step 5: Commit** — `fix(validation): write plane reports before exiting on failure`

### Task 19: Every validator script fails fast (finding 19)

**Files:**
- Create: `tests/unit/test_script_safety.py`
- Modify: `scripts/run-unit-tests.sh`, `scripts/validate-at-e3-008.sh`, `validate-at-e3-010.sh`, `validate-at-e3-012.sh`, `validate-epic-3-final.sh`, `validate-issue-109.sh`, `validate-security-plane.sh`

**Approval:** 8 files — exceeds the 5-file rule; ask before starting.

- [ ] **Step 1: Write the failing test**

```python
import re
from pathlib import Path


def test_bash_scripts_set_strict_mode() -> None:
    offenders = [
        p.name
        for p in Path("scripts").glob("*.sh")
        if len(p.read_text().splitlines()) > 40 and not re.search(r"^set -euo pipefail", p.read_text(), re.M)
    ]
    assert offenders == [], f"missing set -euo pipefail: {offenders}"
```

- [ ] **Step 2: Run, expect FAIL** with the seven names.

- [ ] **Step 3: Add `set -euo pipefail`** after the shebang in each (watch for scripts that rely on unchecked commands; fix those, don't `|| true` them).

- [ ] **Step 4: Verify** — test + `shellcheck` on the seven.

- [ ] **Step 5: Commit** — `chore(scripts): fail fast in one-off validators`

---

## Phase E — Lean cleanup (no approval)

### Task 14: One issue generator, not three (finding 14)

**Files:**
- Delete: `scripts/create_issues_script.sh`
- Modify: `scripts/README.md:133`

- [ ] **Step 1: Confirm no live callers** — `grep -rn "create_issues_script" --exclude-dir=.git --exclude-dir=archive .` returns only the README line.

- [ ] **Step 2: Delete the file, update the README row** to name only `github-issues-generator.sh` (or the canonical `create-issues-from-json.sh`; pick one and say which in the commit body).

- [ ] **Step 3: Verify** — `pre-commit run --all-files` passes; grep returns zero.

- [ ] **Step 4: Commit** — `chore(scripts): remove duplicate issue generator`

### Task 16: Remove dead root files (finding 16)

**Files:**
- Delete: `ACCEPTANCE-REPORT.md`, `SERVICE_MONITOR_FIX.md`, `buildpacks-proof-run.yaml`, `cluster-inventory.txt`
- Ask: `Questions_for_Phil_2718.md`, `Questions_for_Phil_2992.md` (dated today — likely live notes)

- [ ] **Step 1: Re-verify zero references** — `grep -rn <name> Makefile mkdocs.yml .github docs scripts` for each.

- [ ] **Step 2: Delete the four stale files; leave the Questions files until the owner confirms.**

- [ ] **Step 3: Verify** — `mkdocs build --strict` (if mkdocs is installed) or `pre-commit run --all-files`.

- [ ] **Step 4: Commit** — `chore: remove unreferenced root files`

### Task 17: Remove nine unused pins (finding 17)

**Files:**
- Modify: `services/insights/requirements.txt` (remove 3× `opentelemetry-*`, `pyyaml`, `python-dateutil`, `httpx`)
- Modify: `services/experimentation/requirements.txt` (remove `httpx`, `python-dateutil`)
- Modify: `services/vsm/requirements.txt` (remove `python-dateutil`)

**Correction:** keep `psycopg2-binary` in all three — SQLAlchemy loads it as the driver for `postgresql://` URLs. Keep `httpx` in vsm (`integrations/focalboard.py:18`).

- [ ] **Step 1: For each service, create a fresh venv, `pip install -r requirements.txt`, run `pytest services/<svc>/tests` — all pass before the change (baseline).**

- [ ] **Step 2: Remove the pins, reinstall, rerun the tests.**

- [ ] **Step 3: Commit** — `chore(deps): drop unused pins from three services`

### Task 15: Metrics route pilot on one service (finding 15)

**Files:**
- Create: `services/nps/tests/unit/test_metrics_route.py`
- Modify: `services/nps/app/main.py` (replace inline metrics setup with `add_metrics_route`)
- Modify: `services/nps/Dockerfile` (add `COPY common/fawkes_common ./fawkes_common`, matching `services/fawkes-devex-service/Dockerfile:15`)

- [ ] **Step 1: Write the failing test** — `TestClient(app).get("/metrics")` returns 200 and `text/plain` content-type.

- [ ] **Step 2: Run, expect PASS today** (inline route exists) — this test pins behavior before refactor.

- [ ] **Step 3: Replace the inline setup** with `from fawkes_common.metrics import add_metrics_route; add_metrics_route(app)`; add the Dockerfile COPY line.

- [ ] **Step 4: Verify** — test passes; image builds (`docker build services/nps`).

- [ ] **Step 5: Commit** — `refactor(nps): use shared metrics route`

- [ ] **Step 6: Decision point** — report the delta; only then plan the remaining 12 services as a follow-up (each batch ≤5 files). Do not mass-migrate in this plan.

---

## Phase F — Nice to have

### Task 20a: Golden-path validators stop colliding (finding 20)

**Files:**
- Modify: `scripts/validate-golden-path-devex.sh:38,120-156`
- Modify: `scripts/validate-plane-portal.sh:252`
- Create: `tests/unit/test_golden_path_ports.py`

- [ ] **Step 1: Write the failing test** — assert neither script contains the literal `17007` and both use `mktemp` for the catalog response file.

- [ ] **Step 2: Run, expect FAIL.**

- [ ] **Step 3: Use `PORT=$((17007 + RANDOM % 1000))` and `mktemp`; thread `$PORT` through the waits/fetches.**

- [ ] **Step 4: Verify** — test + shellcheck pass.

- [ ] **Step 5: Commit** — `fix(validation): randomize golden-path port and temp files`

### Task 20b: Golden-path workflow concurrency (finding 20, approval required)

**Files:**
- Modify: `.github/workflows/golden-path-verification.yml`

- [ ] **Step 1: Add** `concurrency: { group: golden-path-verification, cancel-in-progress: false }`.
- [ ] **Step 2: Verify** — actionlint.
- [ ] **Step 3: Commit** — `ci: serialize golden-path verification runs`

### Deferred (recorded decision)

Finding 18a (secrets on `argocd login` / `curl` command lines in `scripts/lib/argocd.sh`): no cheap test without stubbing the CLI; local exposure is milliseconds. Revisit if the dev box becomes shared. The workflow half (token in git remote URL, `opencode.yml:181`, `deploy.yml:62`) is covered by Task 1–3 hardening if those workflows are edited anyway.

---

## Suggested PR order

1. Tasks 1–3 (one PR: three workflow files + one test file — approval)
2. Tasks 4–6 (three PRs, each one manifest + one test — approval)
3. Task 11 (one PR)
4. Tasks 7, 10, 12 (one PR each, or 7+10 together — same service)
5. Task 9 (one PR)
6. Task 13 (one PR)
7. Task 19 (approval — 8 files)
8. Tasks 14, 16, 17, 15 (one PR each)
9. Tasks 20a, 20b

## Execution Handoff

Plan complete and saved to `docs/ai-sdlc/audit-remediation/plan.md`. Please review it. Which execution approach would you prefer?

- **Subagent-driven** — a fresh subagent implements each task and a fresh reviewer checks it. Best here: the tasks are independent, several touch security, and a shipped mistake in Phase A/B is expensive.
- **Native** — I implement every task in this session, then one reviewer checks the branch. Cheapest; no independent review until the end.

For this plan I recommend **subagent-driven**, because the first six tasks touch CI credentials and the secrets store, where an unreviewed mistake costs the most.
