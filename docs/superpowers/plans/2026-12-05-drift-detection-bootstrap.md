# Drift Detection for platform/bootstrap/ Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Create a drift-detection script and GitHub Action that detects when live Kubernetes state diverges from Git for `platform/bootstrap/` resources, alerts via existing notification channel, and exits non-zero with a readable diff.

**Architecture:** 
- A new `scripts/detect-drift.sh` script uses `kubectl diff` against the kustomization in `platform/bootstrap/` to compare live cluster state with Git. 
- A GitHub Action workflow (`.github/workflows/detect-bootstrap-drift.yml`) runs on a daily cron schedule and on pushes/PRs touching `platform/bootstrap/**`.
- Alerts are sent via the existing Slack/Mattermost webhook used by Alertmanager (configured via `alertmanager-slack-webhook` secret in `monitoring` namespace) — the script posts a formatted message directly to the webhook URL.
- The script exits non-zero with the diff output when drift is detected, allowing CI to fail and alert.

**Tech Stack:** Bash (script), GitHub Actions (workflow), kubectl (diff), jq (JSON parsing), curl (webhook posting).

**Spec:** This plan implements OC-7 (Drift-detection script for platform/bootstrap/, KL-14).

## Global Constraints

- Follow existing script patterns in `scripts/` (set -euo pipefail, logging functions, usage/help).
- Use `kubectl diff -k platform/bootstrap` for the core comparison.
- Alert webhook URL must come from the existing `alertmanager-slack-webhook` secret in the `monitoring` namespace (or `SLACK_WEBHOOK_URL`/`MATTERMOST_WEBHOOK_URL` repo secret as fallback).
- Script must be executable and pass `shellcheck`.
- Workflow must set `timeout-minutes` and log `job-start`/`job-finish` timestamps for DORA traceability.
- No hardcoded credentials; use GitHub secrets or Kubernetes secrets.
- Follow Conventional Commits for any commits.

## Review Focus

1. **Cluster connectivity missing** — script should exit with clear error (not silent failure) if `kubectl` cannot reach cluster or kubeconfig is invalid.
2. **Webhook secret not configured** — workflow should fail fast with actionable error if neither Kubernetes secret nor repo secret is available.
3. **Large diff output** — script should truncate or summarize diff if extremely large (>1000 lines) to avoid CI log spam, while still exiting non-zero.
4. **False positives from Server-Side Apply fields** — `kubectl diff` may show managedFields/lastAppliedConfig differences that aren't real drift; script should filter these or document the limitation.
5. **Race condition: bootstrap just applied** — if someone runs `bootstrap.sh` moments before the cron runs, the diff may show transient state; script should have a `--retry` or `--wait` option for CI context.

---

### Task 1: Create `scripts/detect-drift.sh`

**Files:**
- Create: `scripts/detect-drift.sh`
- Test: Manual verification via `./scripts/detect-drift.sh --dry-run` against a live cluster

**Interfaces:**
- Consumes: Kubernetes cluster access via kubeconfig (KUBECONFIG env or default), `platform/bootstrap/` kustomization
- Produces: Exit code 0 (no drift), 1 (drift detected), 2 (error); stdout/stderr with diff and summary

- [ ] **Step 1.1: Write the script skeleton with logging, usage, and argument parsing**

```bash
#!/usr/bin/env bash
# =============================================================================
# FILE: scripts/detect-drift.sh
# PURPOSE: Detect drift between live Kubernetes state and Git for platform/bootstrap/
# USAGE: ./scripts/detect-drift.sh [--dry-run] [--namespace <ns>] [--webhook-url <url>] [--retry <count>] [--retry-interval <sec>]
# DEPENDENCIES: kubectl, jq, curl
# =============================================================================
set -euo pipefail
```

- [ ] **Step 1.2: Implement prerequisites check (kubectl, cluster connectivity, bootstrap directory)**

Verify `kubectl` exists, cluster is reachable, `platform/bootstrap/kustomization.yaml` exists.

- [ ] **Step 1.3: Implement `kubectl diff -k platform/bootstrap` capture**

Run `kubectl diff -k platform/bootstrap` (or with `--namespace` if specified), capture output and exit code. Exit code 0 = no diff, 1 = diff found, >1 = error.

- [ ] **Step 1.4: Implement diff formatting and filtering**

Filter out known noise (managedFields, lastAppliedConfig, uid, resourceVersion, generation). Format diff with headers. Truncate if >1000 lines with summary.

- [ ] **Step 1.5: Implement webhook notification**

If drift detected and webhook URL provided (via arg, env, or fetched from `alertmanager-slack-webhook` secret in `monitoring` ns), POST JSON payload with diff summary, repo, commit, timestamp.

- [ ] **Step 1.6: Implement retry logic for CI context**

Optional `--retry <count> --retry-interval <sec>` to handle transient state after bootstrap apply.

- [ ] **Step 1.7: Set correct exit codes and final output**

Exit 0 = no drift, 1 = drift detected, 2 = error (prereqs, cluster, webhook). Print human-readable summary.

- [ ] **Step 1.8: Make script executable and run shellcheck**

`chmod +x scripts/detect-drift.sh && shellcheck scripts/detect-drift.sh`

- [ ] **Step 1.9: Test manually (dry-run) and commit**

```bash
./scripts/detect-drift.sh --dry-run
git add scripts/detect-drift.sh
git commit -m "feat(tooling): add detect-drift.sh for platform/bootstrap drift detection"
```

---

### Task 2: Create GitHub Action workflow `.github/workflows/detect-bootstrap-drift.yml`

**Files:**
- Create: `.github/workflows/detect-bootstrap-drift.yml`
- Test: Trigger via `workflow_dispatch` and verify it runs

**Interfaces:**
- Consumes: Repository code, `GITHUB_TOKEN`, `KUBECONFIG` secret (base64), `SLACK_WEBHOOK_URL` or `MATTERMOST_WEBHOOK_URL` repo secret (optional, falls back to K8s secret)
- Produces: Workflow run with pass/fail, artifact with diff if drift detected

- [ ] **Step 2.1: Write workflow skeleton with triggers**

```yaml
name: Detect Bootstrap Drift
on:
  schedule:
    - cron: "0 6 * * *"  # daily at 06:00 UTC
  push:
    branches: [main]
    paths:
      - "platform/bootstrap/**"
  pull_request:
    branches: [main]
    paths:
      - "platform/bootstrap/**"
  workflow_dispatch: {}
```

- [ ] **Step 2.2: Add permissions and job configuration**

```yaml
permissions:
  contents: read
  actions: read  # for reading workflow context
jobs:
  detect-drift:
    runs-on: [self-hosted, fawkes-lan]  # or ubuntu-latest if no self-hosted
    timeout-minutes: 10
```

- [ ] **Step 2.3: Add kubeconfig setup step**

Use `GOLDEN_PATH_KUBECONFIG` or `KUBECONFIG` secret (base64) to write `$HOME/.kube/config`.

- [ ] **Step 2.4: Add webhook URL resolution step**

Try to fetch from `alertmanager-slack-webhook` secret in `monitoring` ns via `kubectl`, fall back to `SLACK_WEBHOOK_URL` / `MATTERMOST_WEBHOOK_URL` repo secret.

- [ ] **Step 2.5: Add script execution step**

Run `./scripts/detect-drift.sh --retry 3 --retry-interval 10 --webhook-url "${WEBHOOK_URL}"` (or without webhook URL if not configured). Capture diff output as artifact on failure.

- [ ] **Step 2.6: Add job-start/job-finish logging for DORA**

```yaml
- name: job-start
  run: |
    echo "job-start:$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    echo "sha:${{ github.sha }}"
    echo "workflow:${{ github.workflow }}"
    echo "job:${{ github.job }}"
```

- [ ] **Step 2.7: Upload diff as artifact on drift detection**

Use `actions/upload-artifact` to save diff output when exit code is 1.

- [ ] **Step 2.8: Validate workflow syntax and commit**

```bash
yamllint .github/workflows/detect-bootstrap-drift.yml
git add .github/workflows/detect-bootstrap-drift.yml
git commit -m "ci(tooling): add detect-bootstrap-drift workflow"
```

---

### Task 3: Document dry-run verification in PR

**Files:**
- Modify: PR description (or create `docs/tooling/drift-detection.md` if preferred)

**Interfaces:**
- Produces: Documentation of how to run dry-run verification

- [ ] **Step 3.1: Document dry-run procedure in PR body**

Include commands:
```bash
# Local dry-run (requires cluster access)
./scripts/detect-drift.sh --dry-run

# With custom webhook for testing
./scripts/detect-drift.sh --webhook-url "https://hooks.slack.com/..." --dry-run
```

- [ ] **Step 3.2: Document expected outputs**

No drift: "✅ No drift detected" + exit 0
Drift: "❌ Drift detected" + diff + exit 1
Error: "❌ Error: ..." + exit 2

- [ ] **Step 3.3: Commit documentation (if separate file) or ensure PR body has it**