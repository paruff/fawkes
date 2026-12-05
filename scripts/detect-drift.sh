#!/usr/bin/env bash
# =============================================================================
# FILE: scripts/detect-drift.sh
# PURPOSE: Detect drift between live Kubernetes state and Git for platform/bootstrap/
# USAGE: ./scripts/detect-drift.sh [--dry-run] [--namespace <ns>] [--webhook-url <url>] [--retry <count>] [--retry-interval <sec>]
# DEPENDENCIES: kubectl, jq, curl
# =============================================================================
set -euo pipefail

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
DRY_RUN=0
NAMESPACE=""
WEBHOOK_URL="${SLACK_WEBHOOK_URL:-${MATTERMOST_WEBHOOK_URL:-}}"
RETRY_COUNT=0
RETRY_INTERVAL=10
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BOOTSTRAP_DIR="${ROOT_DIR}/platform/bootstrap"
KUSTOMIZATION_FILE="${BOOTSTRAP_DIR}/kustomization.yaml"

# =============================================================================
# Helper Functions
# =============================================================================

log_info() {
  echo -e "${BLUE}ℹ ${NC}$*"
}

log_success() {
  echo -e "${GREEN}✅${NC} $*"
}

log_warning() {
  echo -e "${YELLOW}⚠️ ${NC}$*"
}

log_error() {
  echo -e "${RED}❌${NC} $*" >&2
}

error_exit() {
  log_error "$1"
  exit 2
}

usage() {
  cat <<EOF
Detect drift between live Kubernetes state and Git for platform/bootstrap/

Usage: $0 [OPTIONS]

Options:
  -h, --help                 Show this help message
  -n, --namespace NS         Kubernetes namespace to diff against (default: from kustomization)
  -d, --dry-run              Show what would be diffed without actually diffing
  -w, --webhook-url URL      Slack/Mattermost webhook URL for drift alerts (or set SLACK_WEBHOOK_URL/MATTERMOST_WEBHOOK_URL env)
  -r, --retry COUNT          Number of retries if diff fails (default: 0)
  -i, --retry-interval SEC   Seconds between retries (default: 10)
  -v, --verbose              Enable verbose output

Examples:
  # Check for drift (exits 0 if no drift, 1 if drift detected, 2 on error)
  $0

  # Dry run to see what would be diffed
  $0 --dry-run

  # Check with custom namespace and webhook
  $0 --namespace argocd --webhook-url "https://hooks.slack.com/..."

  # With retries for CI context (handles transient post-bootstrap state)
  $0 --retry 3 --retry-interval 10

Exit codes:
  0  No drift detected
  1  Drift detected
  2  Error (prerequisites, cluster connectivity, webhook, etc.)

EOF
  exit 0
}

# =============================================================================
# Validation Functions
# =============================================================================

check_prerequisites() {
  log_info "Checking prerequisites..."

  # Check kubectl
  if ! command -v kubectl >/dev/null 2>&1; then
    error_exit "kubectl is not installed. Please install kubectl."
  fi

  # Check jq
  if ! command -v jq >/dev/null 2>&1; then
    error_exit "jq is not installed. Please install jq."
  fi

  # Check curl (needed for webhook)
  if ! command -v curl >/dev/null 2>&1; then
    error_exit "curl is not installed. Please install curl."
  fi

  # Check cluster connectivity
  if ! kubectl cluster-info >/dev/null 2>&1; then
    error_exit "Cannot connect to Kubernetes cluster. Check your kubeconfig."
  fi

  # Check bootstrap directory exists
  if [[ ! -d "${BOOTSTRAP_DIR}" ]]; then
    error_exit "Bootstrap directory not found: ${BOOTSTRAP_DIR}"
  fi

  # Check kustomization file exists
  if [[ ! -f "${KUSTOMIZATION_FILE}" ]]; then
    error_exit "Kustomization file not found: ${KUSTOMIZATION_FILE}"
  fi

  # Validate kustomization
  if ! kubectl kustomize "${BOOTSTRAP_DIR}" >/dev/null 2>&1; then
    error_exit "Invalid kustomization in ${BOOTSTRAP_DIR}"
  fi

  log_success "Prerequisites check passed"
}

resolve_webhook_url() {
  local provided_url="$1"

  # If explicitly provided, use it
  if [[ -n "${provided_url}" ]]; then
    echo "${provided_url}"
    return 0
  fi

  # If already set via env, use it
  if [[ -n "${WEBHOOK_URL}" ]]; then
    echo "${WEBHOOK_URL}"
    return 0
  fi

  # Try to fetch from Kubernetes secret (alertmanager-slack-webhook in monitoring ns)
  log_info "Attempting to fetch webhook URL from Kubernetes secret..."
  local secret_value
  if secret_value=$(kubectl get secret alertmanager-slack-webhook -n monitoring -o jsonpath='{.data.slack-webhook-url}' 2>/dev/null | base64 -d 2>/dev/null); then
    if [[ -n "${secret_value}" ]]; then
      log_success "Found webhook URL in alertmanager-slack-webhook secret"
      echo "${secret_value}"
      return 0
    fi
  fi

  # Try Mattermost webhook key
  if secret_value=$(kubectl get secret alertmanager-slack-webhook -n monitoring -o jsonpath='{.data.mattermost-webhook-url}' 2>/dev/null | base64 -d 2>/dev/null); then
    if [[ -n "${secret_value}" ]]; then
      log_success "Found webhook URL in alertmanager-slack-webhook secret (mattermost)"
      echo "${secret_value}"
      return 0
    fi
  fi

  log_warning "No webhook URL configured (neither provided, nor in env, nor in K8s secret)"
  echo ""
}

send_webhook_alert() {
  local webhook_url="$1"
  local diff_output="$2"
  local status="$3" # "drift" or "error"
  local commit_sha="${GITHUB_SHA:-$(git rev-parse HEAD 2>/dev/null || echo "unknown")}"
  local repo="${GITHUB_REPOSITORY:-paruff/fawkes}"
  local workflow="${GITHUB_WORKFLOW:-manual}"
  local run_id="${GITHUB_RUN_ID:-local}"
  local timestamp
  timestamp=$(date -u +"%Y-%m-%dT%H:%M:%SZ")

  # Truncate diff for webhook (Slack has 40000 char limit, but we'll be conservative)
  local truncated_diff
  truncated_diff=$(echo "${diff_output}" | head -c 3000)
  if [[ ${#diff_output} -gt 3000 ]]; then
    truncated_diff+="\n\n... (truncated, see CI logs for full diff)"
  fi

  local color
  local title
  if [[ "${status}" == "drift" ]]; then
    color="danger"
    title="🔴 Bootstrap Drift Detected"
  else
    color="warning"
    title="🟡 Bootstrap Drift Check Error"
  fi

  # Build JSON payload for Slack/Mattermost
  local payload
  payload=$(jq -n \
    --arg title "${title}" \
    --arg color "${color}" \
    --arg repo "${repo}" \
    --arg commit "${commit_sha}" \
    --arg workflow "${workflow}" \
    --arg run_id "${run_id}" \
    --arg timestamp "${timestamp}" \
    --arg diff "${truncated_diff}" \
    '{
      attachments: [{
        title: $title,
        color: $color,
        fields: [
          {title: "Repository", value: $repo, short: true},
          {title: "Commit", value: $commit, short: true},
          {title: "Workflow", value: $workflow, short: true},
          {title: "Run ID", value: $run_id, short: true},
          {title: "Timestamp", value: $timestamp, short: false}
        ],
        text: "```" + $diff + "```",
        footer: "Fawkes Bootstrap Drift Detection",
        ts: (now | floor)
      }]
    }')

  log_info "Sending webhook alert..."
  local response
  response=$(curl -s -w "\n%{http_code}" -X POST \
    -H "Content-Type: application/json" \
    -d "${payload}" \
    "${webhook_url}" 2>/dev/null || true)

  local http_code
  http_code=$(echo "${response}" | tail -1)

  if [[ "${http_code}" -ge 200 && "${http_code}" -lt 300 ]]; then
    log_success "Webhook alert sent successfully"
  else
    log_warning "Webhook alert failed (HTTP ${http_code})"
    # Don't fail the script for webhook failures - drift detection is primary
  fi
}

filter_diff_noise() {
  local diff_input="$1"

  # Filter out known noise fields that change but aren't real drift:
  # - managedFields (server-side apply metadata)
  # - lastAppliedConfig (kubectl apply annotation)
  # - uid, resourceVersion, generation (system metadata)
  # - creationTimestamp
  # - selfLink (deprecated)
  echo "${diff_input}" | grep -v -E '^\s*(managedFields|lastAppliedConfig|uid|resourceVersion|generation|creationTimestamp|selfLink):' || true
}

truncate_diff() {
  local diff_input="$1"
  local max_lines=1000

  local line_count
  line_count=$(echo "${diff_input}" | wc -l | tr -d ' ')

  if [[ ${line_count} -gt ${max_lines} ]]; then
    echo "${diff_input}" | head -n ${max_lines}
    echo ""
    echo "... (diff truncated: ${line_count} total lines, showing first ${max_lines})"
  else
    echo "${diff_input}"
  fi
}

run_kubectl_diff() {
  local ns_args=()
  if [[ -n "${NAMESPACE}" ]]; then
    ns_args=("-n" "${NAMESPACE}")
  fi

  if [[ ${DRY_RUN} -eq 1 ]]; then
    log_info "[DRY-RUN] Would run: kubectl diff -k ${BOOTSTRAP_DIR} ${ns_args[*]}"
    kubectl kustomize "${BOOTSTRAP_DIR}" | head -50
    return 0
  fi

  log_info "Running kubectl diff against live cluster..."

  local diff_output
  local diff_exit_code=0

  # Run kubectl diff - it returns:
  #   0 = no differences
  #   1 = differences found
  #   >1 = error
  diff_output=$(kubectl diff -k "${BOOTSTRAP_DIR}" "${ns_args[@]}" 2>&1) || diff_exit_code=$?

  # Filter noise
  diff_output=$(filter_diff_noise "${diff_output}")

  # Truncate if too large
  diff_output=$(truncate_diff "${diff_output}")

  echo "${diff_output}"
  return ${diff_exit_code}
}

# =============================================================================
# Main Function
# =============================================================================

main() {
  local webhook_url_arg=""

  # Parse arguments
  while [[ $# -gt 0 ]]; do
    case $1 in
    -h | --help)
      usage
      ;;
    -n | --namespace)
      NAMESPACE="$2"
      shift 2
      ;;
    -d | --dry-run)
      DRY_RUN=1
      shift
      ;;
    -w | --webhook-url)
      webhook_url_arg="$2"
      shift 2
      ;;
    -r | --retry)
      RETRY_COUNT="$2"
      shift 2
      ;;
    -i | --retry-interval)
      RETRY_INTERVAL="$2"
      shift 2
      ;;
    -v | --verbose)
      set -x
      shift
      ;;
    *)
      log_error "Unknown option: $1"
      usage
      ;;
    esac
  done

  echo ""
  echo "╔═══════════════════════════════════════════════════════════╗"
  echo "║         Fawkes Bootstrap Drift Detection                 ║"
  echo "╚═══════════════════════════════════════════════════════════╝"
  echo ""

  # Resolve webhook URL early so we can validate
  WEBHOOK_URL=$(resolve_webhook_url "${webhook_url_arg}")

  # Run prerequisites check
  check_prerequisites

  if [[ ${DRY_RUN} -eq 1 ]]; then
    run_kubectl_diff
    log_info "[DRY-RUN] No changes applied"
    exit 0
  fi

  # Retry logic for CI context
  local attempt=0
  local diff_output=""
  local diff_exit_code=0

  while true; do
    diff_output=$(run_kubectl_diff) || diff_exit_code=$?

    # Exit code 0 = no diff, 1 = diff found, >1 = error
    if [[ ${diff_exit_code} -eq 0 ]]; then
      log_success "No drift detected"
      exit 0
    elif [[ ${diff_exit_code} -eq 1 ]]; then
      # Drift detected - check if we should retry
      if [[ ${attempt} -lt ${RETRY_COUNT} ]]; then
        log_warning "Drift detected, but retrying (attempt $((attempt + 1))/${RETRY_COUNT})..."
        attempt=$((attempt + 1))
        sleep "${RETRY_INTERVAL}"
        continue
      fi

      log_error "Drift detected!"
      echo ""
      echo "=== DIFF ==="
      echo "${diff_output}"
      echo "============"
      echo ""

      # Send webhook alert if configured
      if [[ -n "${WEBHOOK_URL}" ]]; then
        send_webhook_alert "${WEBHOOK_URL}" "${diff_output}" "drift"
      else
        log_warning "No webhook URL configured - skipping alert"
      fi

      exit 1
    else
      # Error (exit code > 1)
      log_error "kubectl diff failed with exit code ${diff_exit_code}"
      echo "${diff_output}"

      if [[ -n "${WEBHOOK_URL}" ]]; then
        send_webhook_alert "${WEBHOOK_URL}" "${diff_output}" "error"
      fi

      exit 2
    fi
  done
}

# =============================================================================
# Script Entry Point
# =============================================================================

main "$@"
