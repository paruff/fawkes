#!/bin/bash
# =============================================================================
# Script: validate-golden-path-devex.sh
# Purpose: Validate the DevEx plane of the python-fawkes-path golden path
#          (#1751 Phase 3): python-fawkes-path is discoverable and usable through
#          the platform's developer-facing surface - a catalog-info.yaml
#          exists, Backstage is deployed, and the component is actually
#          registered in its catalog - not just that Backstage is Running.
#          It also reports whether the component's TechDocs and pipeline status
#          are viewable in Backstage (#1950, #1805). Until those exist they are
#          PENDING: in the report, so the plane is not green, but not a failure
#          unless DEVEX_PORTAL_GATE=1.
# Usage: ./scripts/validate-golden-path-devex.sh [--namespace NS]
# Exit Codes: 0=success, 1=validation failed
# =============================================================================

set -euo pipefail

# shellcheck source=lib/wait-for-http.sh
source "$(dirname "${BASH_SOURCE[0]}")/lib/wait-for-http.sh"
# shellcheck source=lib/golden-path-service.sh
source "$(dirname "${BASH_SOURCE[0]}")/lib/golden-path-service.sh"

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

NAMESPACE="${NAMESPACE:-fawkes}"
SERVICE_NAME="$GOLDEN_PATH_SERVICE"
REFERENCE_REPO="${REFERENCE_REPO:-paruff/${SERVICE_NAME}}"
CATALOG_INFO_PATH="catalog-info.yaml"
REPORT_FILE="reports/golden-path-devex-${GOLDEN_PATH_SERVICE}-validation-$(date +%Y%m%d-%H%M%S).json"
REPORT_DIR="reports"
PF_PID=""
WORK_DIR="${TMPDIR:-/tmp}"
CATALOG_RESP="$WORK_DIR/backstage-catalog-resp.json"
BACKSTAGE_TOKEN=""
PORTAL_GATE="${DEVEX_PORTAL_GATE:-0}"

TOTAL_TESTS=0
PASSED_TESTS=0
FAILED_TESTS=0
PENDING_TESTS=0
declare -a TEST_RESULTS=()

log_info() { echo -e "${BLUE}[INFO]${NC} $1"; }
log_success() { echo -e "${GREEN}[✓]${NC} $1"; }
log_error() { echo -e "${RED}[✗]${NC} $1"; }
log_warning() { echo -e "${YELLOW}[!]${NC} $1"; }

usage() {
  cat << EOF
Usage: $0 [OPTIONS]

Validate the DevEx plane: $GOLDEN_PATH_SERVICE has a catalog-info.yaml, Backstage
is deployed, and the component is actually registered in its catalog.

OPTIONS:
    -n, --namespace NAMESPACE   Workload namespace (default: $NAMESPACE)
    -h, --help                  Show this help message

ENVIRONMENT:
    DEVEX_PORTAL_GATE=1         Fail the plane on PENDING checks (TechDocs, pipeline status)
EOF
}

record_test() {
  local test_name="$1" status="$2" message="$3"
  TOTAL_TESTS=$((TOTAL_TESTS + 1))
  if [ "$status" = "PASS" ]; then
    PASSED_TESTS=$((PASSED_TESTS + 1))
    log_success "$test_name: $message"
  elif [ "$status" = "PENDING" ]; then
    PENDING_TESTS=$((PENDING_TESTS + 1))
    log_warning "$test_name: PENDING - $message"
  else
    FAILED_TESTS=$((FAILED_TESTS + 1))
    log_error "$test_name: $message"
  fi
  TEST_RESULTS+=("$(jq -n --arg n "$test_name" --arg s "$status" --arg m "$message" '{name:$n,status:$s,message:$m}')")
}

cleanup() {
  if [ -n "$PF_PID" ]; then
    kill "$PF_PID" &> /dev/null || true
  fi
}
trap cleanup EXIT

check_catalog_info_exists() {
  log_info "Checking $CATALOG_INFO_PATH exists in $REFERENCE_REPO..."
  if gh api "repos/${REFERENCE_REPO}/contents/${CATALOG_INFO_PATH}" --jq .path &> /dev/null; then
    record_test "catalog-info.yaml Present" "PASS" "$REFERENCE_REPO/$CATALOG_INFO_PATH exists"
  else
    record_test "catalog-info.yaml Present" "FAIL" "$REFERENCE_REPO/$CATALOG_INFO_PATH not found (check gh auth / repo access)"
  fi
}

check_backstage_deployed() {
  log_info "Checking Backstage is deployed and healthy..."
  if ! kubectl get deployment backstage -n "$NAMESPACE" &> /dev/null; then
    record_test "Backstage Deployed" "FAIL" "Deployment 'backstage' not found in namespace '$NAMESPACE' - DevEx plane not verifiable until deployed"
    return 1
  fi

  local ready
  ready=$(kubectl get deployment backstage -n "$NAMESPACE" -o jsonpath='{.status.readyReplicas}' 2> /dev/null || echo 0)
  if [ "${ready:-0}" -ge 1 ]; then
    record_test "Backstage Deployed" "PASS" "$ready replica(s) Ready"
  else
    record_test "Backstage Deployed" "FAIL" "Backstage Deployment has no Ready replicas"
    return 1
  fi
}

check_component_registered() {
  log_info "Checking $SERVICE_NAME is registered in the Backstage catalog..."
  kubectl port-forward -n "$NAMESPACE" svc/backstage 17007:7007 &> "$WORK_DIR/backstage-pf.log" &
  PF_PID=$!
  wait_for_http "http://localhost:17007/api/catalog/entities" 20 > /dev/null || true

  # Backstage answers 401 without a credential: send the plane's catalog-read token.
  local status_code
  BACKSTAGE_TOKEN="${BACKSTAGE_PLANE_TOKEN:-}"
  if [ -z "$BACKSTAGE_TOKEN" ]; then
    BACKSTAGE_TOKEN=$(kubectl get secret backstage-plane-token -n "$NAMESPACE" -o jsonpath='{.data.token}' 2> /dev/null | base64 -d 2> /dev/null || true)
  fi
  status_code=$(curl -s -o "$CATALOG_RESP" -w "%{http_code}" --connect-timeout 5 \
    -H "Authorization: Bearer ${BACKSTAGE_TOKEN}" \
    "http://localhost:17007/api/catalog/entities/by-name/component/default/${SERVICE_NAME}" 2> /dev/null || true)
  status_code="${status_code:-000}"

  if [ "$status_code" = "200" ]; then
    record_test "Component Registered" "PASS" "Backstage catalog returned the '$SERVICE_NAME' component"
    return 0
  elif [ "$status_code" = "404" ]; then
    record_test "Component Registered" "FAIL" "Backstage catalog does not have a '$SERVICE_NAME' component registered (404)"
  else
    record_test "Component Registered" "FAIL" "Could not query Backstage catalog API (HTTP $status_code)"
  fi
  return 1
}

check_techdocs_viewable() {
  log_info "Checking $SERVICE_NAME's TechDocs render in Backstage..."
  local ref status_code
  ref=$(jq -r '.metadata.annotations["backstage.io/techdocs-ref"] // empty' "$CATALOG_RESP" 2> /dev/null || true)
  if [ -z "$ref" ]; then
    record_test "TechDocs Viewable" "PENDING" "catalog entry has no backstage.io/techdocs-ref annotation, so Backstage has no docs to show"
    return 0
  fi
  status_code=$(curl -s -o /dev/null -w "%{http_code}" --connect-timeout 5 \
    -H "Authorization: Bearer ${BACKSTAGE_TOKEN}" \
    "http://localhost:17007/api/techdocs/static/docs/default/component/${SERVICE_NAME}/index.html" 2> /dev/null || true)
  case "${status_code:-000}" in
    200) record_test "TechDocs Viewable" "PASS" "TechDocs index.html served for '$SERVICE_NAME' (techdocs-ref: $ref)" ;;
    401 | 403)
      record_test "TechDocs Viewable" "PENDING" "the plane token cannot read TechDocs (HTTP $status_code): its scope is catalog.entity.read only"
      check_techdocs_source
      ;;
    *) record_test "TechDocs Viewable" "FAIL" "techdocs-ref is set ($ref) but TechDocs returned HTTP ${status_code:-000}: the docs site was not built or published" ;;
  esac
}

# #2992 option C: while the plane token cannot read TechDocs, check the docs source exists in the
# reference repo. This says the docs can be built; it does not say Backstage shows them.
check_techdocs_source() {
  local missing="" f
  for f in mkdocs.yml docs/index.md; do
    gh api "repos/${REFERENCE_REPO}/contents/${f}" --jq .path &> /dev/null || missing="$missing $f"
  done
  if [ -z "$missing" ]; then
    record_test "TechDocs Source" "PASS" "$REFERENCE_REPO has mkdocs.yml and docs/index.md (source only; a mkdocs build is not run here)"
  else
    record_test "TechDocs Source" "FAIL" "$REFERENCE_REPO is missing:$missing, so its TechDocs cannot be built"
  fi
}

check_pipeline_status_viewable() {
  # No CI/CD plugin is in the deployed Backstage image yet (#1949). Report it, never skip it.
  record_test "Pipeline Status Viewable" "PENDING" "Backstage has no pipeline-status plugin for '$SERVICE_NAME' yet (#1949)"
}

generate_report() {
  log_info "Generating test report..."
  mkdir -p "$REPORT_DIR"
  local timestamp pass_rate results_json
  timestamp=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
  pass_rate=0
  [ $TOTAL_TESTS -gt 0 ] && pass_rate=$(awk "BEGIN {printf \"%.2f\", ($PASSED_TESTS/$TOTAL_TESTS)*100}")
  results_json="[]"
  [ ${#TEST_RESULTS[@]} -gt 0 ] && results_json=$(printf '%s\n' "${TEST_RESULTS[@]}" | jq -s '.')

  jq -n \
    --arg plane "devex" \
    --arg test_name "Golden Path - DevEx Plane" \
    --arg timestamp "$timestamp" \
    --arg service "$SERVICE_NAME" \
    --argjson total "$TOTAL_TESTS" --argjson passed "$PASSED_TESTS" --argjson failed "$FAILED_TESTS" \
    --argjson pending "$PENDING_TESTS" \
    --arg pass_rate "${pass_rate}%" --argjson results "$results_json" \
    '{plane:$plane,test_name:$test_name,timestamp:$timestamp,service:$service,summary:{total:$total,passed:$passed,failed:$failed,pending:$pending,pass_rate:$pass_rate},results:$results}' \
    > "$REPORT_FILE"
  log_info "Report saved to: $REPORT_FILE"
}

print_summary() {
  echo ""
  echo "=========================================="
  echo "Golden Path - DevEx Plane Summary"
  echo "=========================================="
  echo "Total: $TOTAL_TESTS  Passed: $PASSED_TESTS  Failed: $FAILED_TESTS  Pending: $PENDING_TESTS"
  if [ $FAILED_TESTS -eq 0 ] && [ $PENDING_TESTS -eq 0 ]; then
    log_success "DevEx plane verified ✅"
    return 0
  elif [ $FAILED_TESTS -eq 0 ] && [ "$PORTAL_GATE" != "1" ]; then
    log_warning "DevEx core checks pass; $PENDING_TESTS portal check(s) pending (set DEVEX_PORTAL_GATE=1 to fail on them)"
    return 0
  else
    log_error "DevEx plane has failures ❌"
    return 1
  fi
}

main() {
  while [[ $# -gt 0 ]]; do
    case $1 in
      -n | --namespace)
        NAMESPACE="$2"
        shift 2
        ;;
      -h | --help)
        usage
        exit 0
        ;;
      *)
        log_error "Unknown option: $1"
        usage
        exit 1
        ;;
    esac
  done

  log_info "Starting golden path devex-plane validation (namespace: $NAMESPACE)..."
  check_catalog_info_exists
  check_backstage_deployed || {
    generate_report
    print_summary
    exit 1
  }
  if check_component_registered; then
    check_techdocs_viewable
  else
    record_test "TechDocs Viewable" "FAIL" "not checked: the component is not in the catalog"
  fi
  kill "$PF_PID" &> /dev/null || true
  PF_PID=""
  check_pipeline_status_viewable
  generate_report
  print_summary
}

main "$@"
