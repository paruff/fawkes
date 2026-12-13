# Drift Detection for platform/bootstrap/ — Implementation Plan

**Goal:** Create a drift-detection script and GitHub Action that detects when live Kubernetes state diverges from Git for `platform/bootstrap/` resources, alerts via existing notification channel, and exits non-zero with a readable diff.

**Architecture:**
- `scripts/detect-drift.sh` uses `kubectl diff -k platform/bootstrap/` to compare live cluster state with Git
- GitHub Action workflow runs on daily cron and on `platform/bootstrap/**` changes
- Alerts sent via existing Slack/Mattermost webhook (from `alertmanager-slack-webhook` K8s secret or repo secrets)
- Script exits non-zero with diff output when drift detected

**Tech Stack:** Bash, GitHub Actions, kubectl, jq, curl

**Spec:** OC-7 (Drift-detection script for platform/bootstrap/, KL-14)

---

## Verification Strategy

| Acceptance Criterion | Verification Method |
|---------------------|---------------------|
| Script exits non-zero with readable diff when live state diverges | Run `./scripts/detect-drift.sh` against cluster with known drift; assert exit code 1 and diff output contains expected changes |
| Action runs on schedule (daily cron) | Trigger workflow via `workflow_dispatch`; verify cron syntax `0 6 * * *` in workflow file |
| Action runs on `platform/bootstrap/**` changes | Push a change to `platform/bootstrap/`; verify workflow triggers |
| Alert payload is valid JSON and log lines never leak into captured data (jq object values need parentheses; log helpers write to stderr) | `scripts/test-detect-drift.sh` runs the script against a fake `kubectl` and `curl`: drift exits 1 with a valid JSON alert carrying the diff, a kubectl error exits 2, no webhook sends nothing |
| Dry-run on current cluster documented and tested | Run `./scripts/detect-drift.sh --dry-run`; verify it shows kustomization output and exits 0 |

---

## Tasks

### Task 1: Create `scripts/detect-drift.sh`

- Prerequisites check (kubectl, jq, curl, cluster connectivity, bootstrap dir)
- `kubectl diff -k platform/bootstrap` with noise filtering (managedFields, lastAppliedConfig, etc.)
- Diff truncation (>1000 lines)
- `--dry-run`, `--retry`, `--webhook-url` options
- Webhook alert via Slack/Mattermost (K8s secret → repo secrets)
- Exit codes: 0 (no drift), 1 (drift), 2 (error)

### Task 2: Create `.github/workflows/detect-bootstrap-drift.yml`

- Triggers: daily cron (06:00 UTC), push/PR to `main` on `platform/bootstrap/**`, `workflow_dispatch`
- Uses `GOLDEN_PATH_KUBECONFIG` for cluster access
- Resolves webhook URL from K8s secret → `SLACK_WEBHOOK_URL` → `MATTERMOST_WEBHOOK_URL`
- Captures diff as artifact on drift detection
- DORA traceability logging (job-start/job-finish)

### Task 3: Document dry-run procedure

- Add usage examples to script help
- Verify `./scripts/detect-drift.sh --dry-run` works locally

---

## Global Constraints

- Follow existing script patterns in `scripts/` (set -euo pipefail, logging functions)
- Use `kubectl diff -k platform/bootstrap` for core comparison
- No hardcoded credentials; use GitHub secrets or Kubernetes secrets
- Follow Conventional Commits
- Pass `shellcheck` and `yamllint`
