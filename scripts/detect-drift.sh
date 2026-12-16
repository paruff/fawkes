#!/usr/bin/env bash
# scripts/detect-drift.sh — Detect drift between live K8s state and Git for platform/bootstrap/
# Usage: ./scripts/detect-drift.sh [--dry-run] [--namespace <ns>] [--webhook-url <url>] [--retry <count>] [--retry-interval <sec>]
# Dependencies: kubectl, jq, curl
set -euo pipefail

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

DRY_RUN=0
NAMESPACE=""
WEBHOOK_URL="${SLACK_WEBHOOK_URL:-${MATTERMOST_WEBHOOK_URL:-}}"
RETRY_COUNT=0
RETRY_INTERVAL=10
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BOOTSTRAP_DIR="${ROOT_DIR}/platform/bootstrap"
KUSTOMIZATION_FILE="${BOOTSTRAP_DIR}/kustomization.yaml"

# Logs go to stderr: functions here are called inside $(...), and stdout is their data.
log_info() { echo -e "${BLUE}ℹ ${NC}$*" >&2; }
log_success() { echo -e "${GREEN}✅${NC} $*" >&2; }
log_warning() { echo -e "${YELLOW}⚠️ ${NC}$*" >&2; }
log_error() { echo -e "${RED}❌${NC} $*" >&2; }
error_exit() {
  log_error "$1"
  exit 2
}

usage() {
  cat << EOF
Detect drift between live Kubernetes state and Git for platform/bootstrap/

Usage: $0 [OPTIONS]

Options:
  -h, --help                 Show this help message
  -n, --namespace NS         Kubernetes namespace (default: from kustomization)
  -d, --dry-run              Show what would be diffed without actually diffing
  -w, --webhook-url URL      Slack/Mattermost webhook URL (or set SLACK_WEBHOOK_URL/MATTERMOST_WEBHOOK_URL env)
  -r, --retry COUNT          Number of retries if diff fails (default: 0)
  -i, --retry-interval SEC   Seconds between retries (default: 10)
  -v, --verbose              Enable verbose output

Examples:
  $0                                          # Check for drift
  $0 --dry-run                                # Dry run
  $0 --namespace argocd --webhook-url "..."   # Custom namespace + webhook
  $0 --retry 3 --retry-interval 10            # With retries for CI

Exit codes: 0=no drift, 1=drift detected, 2=error
EOF
  exit 0
}

check_prerequisites() {
  log_info "Checking prerequisites..."
  for cmd in kubectl jq curl; do
    command -v "$cmd" > /dev/null 2>&1 || error_exit "$cmd not installed. Please install $cmd."
  done
  kubectl cluster-info > /dev/null 2>&1 || error_exit "Cannot connect to Kubernetes cluster."
  [[ -d "${BOOTSTRAP_DIR}" ]] || error_exit "Bootstrap dir not found: ${BOOTSTRAP_DIR}"
  [[ -f "${KUSTOMIZATION_FILE}" ]] || error_exit "Kustomization not found: ${KUSTOMIZATION_FILE}"
  kubectl kustomize "${BOOTSTRAP_DIR}" > /dev/null 2>&1 || error_exit "Invalid kustomization in ${BOOTSTRAP_DIR}"
  log_success "Prerequisites check passed"
}

resolve_webhook_url() {
  local provided_url="$1"
  [[ -n "${provided_url}" ]] && {
    echo "${provided_url}"
    return 0
  }
  [[ -n "${WEBHOOK_URL}" ]] && {
    echo "${WEBHOOK_URL}"
    return 0
  }
  log_info "Attempting to fetch webhook URL from Kubernetes secret..."
  local secret_value
  if secret_value=$(kubectl get secret alertmanager-slack-webhook -n monitoring -o jsonpath='{.data.slack-webhook-url}' 2> /dev/null | base64 -d 2> /dev/null); then
    if [[ -n "${secret_value}" ]]; then
      log_success "Found webhook URL in alertmanager-slack-webhook secret"
      echo "${secret_value}"
      return 0
    fi
  fi
  if secret_value=$(kubectl get secret alertmanager-slack-webhook -n monitoring -o jsonpath='{.data.mattermost-webhook-url}' 2> /dev/null | base64 -d 2> /dev/null); then
    if [[ -n "${secret_value}" ]]; then
      log_success "Found webhook URL in alertmanager-slack-webhook secret (mattermost)"
      echo "${secret_value}"
      return 0
    fi
  fi
  log_warning "No webhook URL configured"
  echo ""
}

send_webhook_alert() {
  local webhook_url="$1" diff_output="$2" status="$3"
  local commit_sha="${GITHUB_SHA:-$(git rev-parse HEAD 2> /dev/null || echo "unknown")}"
  local repo="${GITHUB_REPOSITORY:-paruff/fawkes}" workflow="${GITHUB_WORKFLOW:-manual}" run_id="${GITHUB_RUN_ID:-local}"
  local timestamp
  timestamp=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
  local truncated_diff
  truncated_diff=$(echo "${diff_output}" | head -c 3000)
  [[ ${#diff_output} -gt 3000 ]] && truncated_diff+="\n\n... (truncated)"
  local color title
  if [[ "${status}" == "drift" ]]; then
    color="danger"
    title="🔴 Bootstrap Drift Detected"
  else
    color="warning"
    title="🟡 Bootstrap Drift Check Error"
  fi
  local payload
  payload=$(jq -n --arg title "${title}" --arg color "${color}" --arg repo "${repo}" --arg commit "${commit_sha}" --arg workflow "${workflow}" --arg run_id "${run_id}" --arg timestamp "${timestamp}" --arg diff "${truncated_diff}" '{attachments:[{title:$title,color:$color,fields:[{title:"Repository",value:$repo,short:true},{title:"Commit",value:$commit,short:true},{title:"Workflow",value:$workflow,short:true},{title:"Run ID",value:$run_id,short:true},{title:"Timestamp",value:$timestamp,short:false}],text:("```"+$diff+"```"),footer:"Fawkes Bootstrap Drift Detection",ts:(now|floor)}]}')
  log_info "Sending webhook alert..."
  local response
  response=$(curl -s -w "\n%{http_code}" -X POST -H "Content-Type: application/json" -d "${payload}" "${webhook_url}" 2> /dev/null || true)
  local http_code
  http_code=$(echo "${response}" | tail -1)
  if [[ "${http_code}" -ge 200 && "${http_code}" -lt 300 ]]; then
    log_success "Webhook alert sent"
  else
    log_warning "Webhook alert failed (HTTP ${http_code})"
  fi
}

truncate_diff() {
  local diff_input="$1" max_lines=1000 line_count
  line_count=$(echo "${diff_input}" | wc -l | tr -d ' ')
  if [[ ${line_count} -gt ${max_lines} ]]; then
    echo "${diff_input}" | head -n ${max_lines}
    echo ""
    echo "... (diff truncated: ${line_count} total lines, showing first ${max_lines})"
  else
    echo "${diff_input}"
  fi
}

# Compares Git with the cluster using reads only. `kubectl diff` is not read-only (it sends a dry-run apply, which needs
# create and patch), and the account CI logs in as is read-only on purpose (#3156). Exit: 0 same, 1 drift, 2 error.
run_drift_check() {
  local ns_args=()
  [[ -n "${NAMESPACE}" ]] && ns_args=("-n" "${NAMESPACE}")
  if [[ ${DRY_RUN} -eq 1 ]]; then
    log_info "[DRY-RUN] Would compare: kubectl kustomize ${BOOTSTRAP_DIR} against kubectl get ${ns_args[*]}"
    kubectl kustomize "${BOOTSTRAP_DIR}" | head -50
    return 0
  fi
  log_info "Comparing Git with the live cluster (reads only)..."
  local rendered desired live_raw live_err live_items other findings
  rendered=$(kubectl kustomize "${BOOTSTRAP_DIR}") || {
    echo "kubectl kustomize failed"
    return 2
  }
  desired=$(printf '%s\n' "${rendered}" | kubectl create --dry-run=client --validate=false -f - -o json | jq -s '[.[] | if .kind == "List" then .items[] else . end]') || {
    echo "could not render ${BOOTSTRAP_DIR} to JSON"
    return 2
  }
  live_err=$(mktemp)
  # `get -f` exits 1 when an object is missing and still prints the ones it found; only NotFound is expected.
  live_raw=$(printf '%s\n' "${rendered}" | kubectl get -f - "${ns_args[@]}" -o json 2> "${live_err}") || true
  other=$(grep -v -e 'NotFound' -e '^[[:space:]]*$' "${live_err}" || true)
  rm -f "${live_err}"
  if [[ -n "${other}" ]]; then
    echo "${other}"
    return 2
  fi
  live_items=$(printf '%s' "${live_raw:-[]}" | jq 'if type == "array" then . elif .kind == "List" then .items else [.] end') || {
    echo "could not read the live objects"
    return 2
  }
  findings=$(jq -n -r --argjson desired "${desired}" --argjson live "${live_items}" -f "${ROOT_DIR}/scripts/detect-drift.jq") || {
    echo "comparison failed"
    return 2
  }
  [[ -z "${findings}" ]] && return 0
  truncate_diff "${findings}"
  return 1
}

main() {
  local webhook_url_arg=""
  while [[ $# -gt 0 ]]; do
    case $1 in
      -h | --help) usage ;;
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
  WEBHOOK_URL=$(resolve_webhook_url "${webhook_url_arg}")
  check_prerequisites
  if [[ ${DRY_RUN} -eq 1 ]]; then
    run_drift_check
    log_info "[DRY-RUN] No changes applied"
    exit 0
  fi
  local attempt=0 diff_output="" diff_exit_code=0
  while true; do
    diff_output=$(run_drift_check) || diff_exit_code=$?
    if [[ ${diff_exit_code} -eq 0 ]]; then
      log_success "No drift detected"
      exit 0
    elif [[ ${diff_exit_code} -eq 1 ]]; then
      if [[ ${attempt} -lt ${RETRY_COUNT} ]]; then
        log_warning "Drift detected, retrying (attempt $((attempt + 1))/${RETRY_COUNT})..."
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
      if [[ -n "${WEBHOOK_URL}" ]]; then
        send_webhook_alert "${WEBHOOK_URL}" "${diff_output}" "drift"
      else
        log_warning "No webhook URL configured - skipping alert"
      fi
      exit 1
    else
      log_error "drift check failed with exit code ${diff_exit_code}"
      echo "${diff_output}"
      if [[ -n "${WEBHOOK_URL}" ]]; then
        send_webhook_alert "${WEBHOOK_URL}" "${diff_output}" "error"
      fi
      exit 2
    fi
  done
}
main "$@"
