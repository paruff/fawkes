#!/usr/bin/env bash
# =============================================================================
# Script: validate-golden-path-admission.sh
# Purpose: Validate the admission half of AC-BETA-06 (#3058): the cluster treats
#          an image the golden-path pipeline did not sign as a violation.
#          Audit mode: the unsigned image is admitted with a warning naming the
#          policy. Enforce mode: it is denied, and the denial names the policy.
#          Nothing is created: the probe is a server-side dry run.
# Usage: ./scripts/validate-golden-path-admission.sh [--namespace NS]
# Exit Codes: 0=success, 1=validation failed
# =============================================================================

set -euo pipefail

POLICY="verify-golden-path-images"
NAMESPACE="${WORKLOAD_NAMESPACE:-staging}"
REPORT_DIR="reports"
REPORT_FILE="${REPORT_DIR}/golden-path-admission-validation-$(date +%Y%m%d-%H%M%S).json"

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

log_info() { echo -e "${BLUE}[INFO]${NC} $1"; }
log_success() { echo -e "${GREEN}[✓]${NC} $1"; }
log_error() { echo -e "${RED}[✗]${NC} $1"; }
log_warning() { echo -e "${YELLOW}[!]${NC} $1"; }

while [[ $# -gt 0 ]]; do
  case $1 in
    -n | --namespace)
      NAMESPACE="$2"
      shift 2
      ;;
    -h | --help)
      sed -n 2,13p "$0"
      exit 0
      ;;
    *)
      log_error "Unknown option: $1"
      exit 1
      ;;
  esac
done

TOTAL=0
FAILED=0
declare -a RESULTS=()

# record NAME STATUS MESSAGE (STATUS is PASS, WARN or FAIL)
record() {
  TOTAL=$((TOTAL + 1))
  if [ "$2" = "PASS" ]; then
    log_success "$1: $3"
  elif [ "$2" = "WARN" ]; then
    log_warning "$1: $3"
  else
    FAILED=$((FAILED + 1))
    log_error "$1: $3"
  fi
  RESULTS+=("$(jq -n --arg n "$1" --arg s "$2" --arg m "$3" '{name: $n, status: $s, message: $m}')")
}

command -v kubectl > /dev/null || {
  log_error "kubectl not found"
  exit 1
}
command -v jq > /dev/null || {
  log_error "jq not found"
  exit 1
}

PROBE_POD="apiVersion: v1
kind: Pod
metadata:
  name: admission-probe
  labels: {app: admission-probe, version: v1, component: probe, managed-by: fawkes}
spec:
  securityContext: {runAsNonRoot: true, runAsUser: 1001, seccompProfile: {type: RuntimeDefault}}
  containers:
    - name: app
      image: ghcr.io/paruff/admission-probe-unsigned:v0
      securityContext: {allowPrivilegeEscalation: false, capabilities: {drop: [ALL]}}
      resources: {limits: {cpu: 50m, memory: 32Mi}, requests: {cpu: 10m, memory: 16Mi}}"

log_info "Admission check: policy $POLICY, namespace $NAMESPACE"

# 1. The policy exists, and which mode it runs in.
mode=$(kubectl get clusterpolicy "$POLICY" -o jsonpath='{.spec.validationFailureAction}' 2> /dev/null || true)
if [ -z "$mode" ]; then
  record "Policy exists" "FAIL" "ClusterPolicy $POLICY not found, so nothing checks image signatures"
  mode="unknown"
else
  record "Policy exists" "PASS" "$POLICY runs in $mode mode"
fi

# 2. An unsigned image in a golden-path namespace is flagged (Audit) or refused (Enforce).
if [ "$mode" != "unknown" ]; then
  set +e
  probe_out=$(printf '%s\n' "$PROBE_POD" | kubectl create -n "$NAMESPACE" --dry-run=server -f - 2>&1)
  probe_rc=$?
  set -e
  names_policy=false
  grep -q "$POLICY" <<< "$probe_out" && names_policy=true
  if [ "$mode" = "Enforce" ]; then
    if [ "$probe_rc" -ne 0 ] && [ "$names_policy" = true ]; then
      record "Unsigned image refused" "PASS" "dry run in $NAMESPACE was denied and the message names $POLICY"
    else
      record "Unsigned image refused" "FAIL" "dry run in $NAMESPACE was not denied by $POLICY (exit $probe_rc)"
    fi
  elif [ "$probe_rc" -eq 0 ] && [ "$names_policy" = true ]; then
    record "Unsigned image flagged" "PASS" "dry run in $NAMESPACE was admitted with a warning naming $POLICY (Audit)"
  else
    record "Unsigned image flagged" "FAIL" "dry run in $NAMESPACE gave no warning from $POLICY (exit $probe_rc)"
  fi

  # 3. Kyverno must be able to read the registry, or it cannot tell signed from unsigned.
  if grep -q "requested access to the resource is denied" <<< "$probe_out"; then
    msg="Kyverno cannot read ghcr.io (access denied): it needs an image pull secret from OpenBao before Enforce"
    if [ "$mode" = "Enforce" ]; then
      record "Registry readable" "FAIL" "$msg"
    else
      record "Registry readable" "WARN" "$msg"
    fi
  else
    record "Registry readable" "PASS" "no registry access error in the probe"
  fi
fi

# 4. The policy report shows no violation from a real workload.
fail_count=0
error_count=0
for ns in staging prod; do
  rep=$(kubectl get policyreport -n "$ns" -o json 2> /dev/null || echo '{"items":[]}')
  f=$(jq --arg p "$POLICY" '[.items[].results[]? | select(.policy == $p and .result == "fail")] | length' <<< "$rep")
  e=$(jq --arg p "$POLICY" '[.items[].results[]? | select(.policy == $p and .result == "error")] | length' <<< "$rep")
  fail_count=$((fail_count + f))
  error_count=$((error_count + e))
done
if [ "$fail_count" -gt 0 ]; then
  record "Policy report: failures" "FAIL" "$fail_count result(s) in staging/prod are images the policy says are not signed by the pipeline"
else
  record "Policy report: failures" "PASS" "no failed results in staging or prod"
fi
if [ "$error_count" -gt 0 ]; then
  msg="$error_count result(s) in staging/prod could not be checked"
  if [ "$mode" = "Enforce" ]; then
    record "Policy report: errors" "FAIL" "$msg"
  else
    record "Policy report: errors" "WARN" "$msg (Audit)"
  fi
fi

mkdir -p "$REPORT_DIR"
printf '%s\n' "${RESULTS[@]}" | jq -s --arg mode "$mode" --arg ns "$NAMESPACE" --argjson failed "$FAILED" \
  '{test: "golden-path-admission", policy_mode: $mode, namespace: $ns, failed: $failed, tests: .}' > "$REPORT_FILE"
log_info "Report: $REPORT_FILE"

if [ "$FAILED" -gt 0 ]; then
  log_error "Admission validation FAILED ($FAILED of $TOTAL checks)"
  exit 1
fi
log_success "Admission validation PASSED ($TOTAL checks)"
