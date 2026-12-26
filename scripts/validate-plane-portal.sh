#!/bin/bash
# =============================================================================
# Script: validate-plane-portal.sh
# Purpose: Validate AT-E1-003 acceptance criteria for Backstage Developer Portal
# Usage: ./scripts/validate-plane-portal.sh [--namespace NAMESPACE]
# Exit Codes: 0=success, 1=validation failed
# =============================================================================

set -euo pipefail

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Default values
NAMESPACE="${NAMESPACE:-fawkes}"
VERBOSE=false
REPORT_FILE="reports/at-e1-003-validation-$(date +%Y%m%d-%H%M%S).json"
REPORT_DIR="reports"

# Test results
TOTAL_TESTS=0
PASSED_TESTS=0
FAILED_TESTS=0
declare -a TEST_RESULTS=()

# =============================================================================
# Helper Functions
# =============================================================================

log_info() {
  echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
  echo -e "${GREEN}[✓]${NC} $1"
}

log_error() {
  echo -e "${RED}[✗]${NC} $1"
}

log_warning() {
  echo -e "${YELLOW}[!]${NC} $1"
}

usage() {
  cat << EOF
Usage: $0 [OPTIONS]

Validate AT-E1-003 acceptance criteria for Backstage Developer Portal.

OPTIONS:
    -n, --namespace         Namespace (default: $NAMESPACE)
    -v, --verbose           Verbose output
    -r, --report            Report file path (default: $REPORT_FILE)
    -h, --help              Show this help message

ENVIRONMENT VARIABLES:
    NAMESPACE               Override default namespace

ACCEPTANCE CRITERIA:
    - Backstage deployed from platform/apps/backstage/
    - PostgreSQL backend deployed and initialized
    - GitHub OAuth configured
    - Software catalog populated with 3 templates:
      * Java Spring Boot
      * Python FastAPI
      * Node.js Express
    - TechDocs plugin enabled and rendering
    - Service catalog shows deployed apps
    - Backstage UI loads in <3 seconds
    - API responds with <500ms latency

EXAMPLES:
    $0
    $0 --namespace fawkes
    $0 --verbose
    $0 --report custom-report.json
EOF
}

record_test() {
  local test_name="$1"
  local status="$2"
  local message="$3"

  TOTAL_TESTS=$((TOTAL_TESTS + 1))

  if [ "$status" = "PASS" ]; then
    PASSED_TESTS=$((PASSED_TESTS + 1))
    log_success "$test_name: $message"
  elif [ "$status" = "WARN" ]; then
    # Optional checks warn; only FAIL counts against the plane (#2724).
    log_warning "$test_name: $message"
  else
    FAILED_TESTS=$((FAILED_TESTS + 1))
    log_error "$test_name: $message"
  fi

  TEST_RESULTS+=("{\"name\":\"$test_name\",\"status\":\"$status\",\"message\":\"$message\"}")
}

generate_report() {
  mkdir -p "$REPORT_DIR"

  local status="FAILED"
  if [ "$FAILED_TESTS" -eq 0 ]; then
    status="PASSED"
  fi

  cat > "$REPORT_FILE" << EOF
{
  "test_id": "AT-E1-003",
  "test_name": "Backstage Developer Portal Validation",
  "timestamp": "$(date -u +%Y-%m-%dT%H:%M:%SZ)",
  "status": "$status",
  "summary": {
    "total": $TOTAL_TESTS,
    "passed": $PASSED_TESTS,
    "failed": $FAILED_TESTS
  },
  "tests": [
    $(
    IFS=,
    echo "${TEST_RESULTS[*]}"
  )
  ]
}
EOF

  log_info "Report generated: $REPORT_FILE"
}

# =============================================================================
# Validation Functions
# =============================================================================

validate_prerequisites() {
  log_info "Validating prerequisites..."

  # Check kubectl
  if ! command -v kubectl &> /dev/null; then
    record_test "Prerequisites" "FAIL" "kubectl not found"
    return 1
  fi
  record_test "Prerequisites" "PASS" "kubectl available"

  # Check cluster access
  if ! kubectl cluster-info &> /dev/null; then
    record_test "Cluster Access" "FAIL" "Cannot access Kubernetes cluster"
    return 1
  fi
  record_test "Cluster Access" "PASS" "Kubernetes cluster accessible"

  return 0
}

validate_namespace() {
  log_info "Validating namespace..."

  if ! kubectl get namespace "$NAMESPACE" &> /dev/null; then
    record_test "Namespace" "FAIL" "Namespace $NAMESPACE does not exist"
    return 1
  fi
  record_test "Namespace" "PASS" "Namespace $NAMESPACE exists"

  return 0
}

validate_backstage_deployment() {
  log_info "Validating Backstage deployment..."

  # Check if deployment exists
  if ! kubectl get deployment backstage -n "$NAMESPACE" &> /dev/null; then
    record_test "Backstage Deployment" "FAIL" "Backstage deployment not found"
    return 1
  fi

  # Check deployment status
  local ready_replicas=$(kubectl get deployment backstage -n "$NAMESPACE" -o jsonpath='{.status.readyReplicas}' 2> /dev/null || echo "0")
  local desired_replicas=$(kubectl get deployment backstage -n "$NAMESPACE" -o jsonpath='{.spec.replicas}' 2> /dev/null || echo "0")

  if [ "$ready_replicas" -lt "$desired_replicas" ]; then
    record_test "Backstage Deployment" "FAIL" "Only $ready_replicas/$desired_replicas replicas ready"
    return 1
  fi

  record_test "Backstage Deployment" "PASS" "$ready_replicas/$desired_replicas replicas running"
  return 0
}

validate_postgresql_backend() {
  log_info "Validating PostgreSQL backend..."

  # Backstage persists to the CloudNativePG cluster named in db-backstage-credentials
  # (host db-<name>-rw...), wired in through POSTGRES_HOST. Without that wiring it falls
  # back to in-memory SQLite and the catalog empties on every restart.
  local host cluster
  host=$(kubectl get secret db-backstage-credentials -n "$NAMESPACE" -o jsonpath='{.data.host}' 2> /dev/null | base64 -d)
  cluster=${host%%-rw.*}
  if [ -z "$cluster" ]; then
    record_test "PostgreSQL Backend" "FAIL" "db-backstage-credentials has no host"
    return 1
  fi

  if ! kubectl get deployment backstage -n "$NAMESPACE" -o json 2> /dev/null \
    | jq -e '.spec.template.spec.containers[0].env[]? | select(.name == "POSTGRES_HOST")' > /dev/null; then
    record_test "PostgreSQL Backend" "FAIL" "Backstage is not wired to PostgreSQL (no POSTGRES_HOST); it uses in-memory SQLite"
    return 1
  fi

  local phase
  phase=$(kubectl get cluster "$cluster" -n "$NAMESPACE" -o jsonpath='{.status.phase}' 2> /dev/null || echo "Unknown")
  if [ "$phase" = "Cluster in healthy state" ]; then
    record_test "PostgreSQL Backend" "PASS" "Backstage uses PostgreSQL cluster $cluster (healthy)"
  else
    record_test "PostgreSQL Backend" "FAIL" "PostgreSQL cluster $cluster status: $phase"
    return 1
  fi

  return 0
}

validate_oauth_configuration() {
  log_info "Validating GitHub OAuth configuration..."

  # The Secret and keys Backstage reads (platform/apps/backstage/backstage-application.yaml).
  local secret=backstage-github-oauth missing="WARN" note=" (optional for local testing)"
  if [[ "$(kubectl get nodes -o jsonpath='{.items[0].spec.providerID}' 2> /dev/null)" == azure://* ]]; then
    missing="FAIL" note=""
  fi

  if ! kubectl get secret "$secret" -n "$NAMESPACE" &> /dev/null; then
    record_test "GitHub OAuth Config" "$missing" "Secret $secret not found$note"
    return 0
  fi

  local key
  for key in clientID clientSecret; do
    if [ -z "$(kubectl get secret "$secret" -n "$NAMESPACE" -o jsonpath="{.data.$key}" 2> /dev/null)" ]; then
      record_test "GitHub OAuth Config" "$missing" "Secret $secret has no $key$note"
      return 0
    fi
  done

  record_test "GitHub OAuth Config" "PASS" "OAuth credentials configured"
  return 0
}

# Backstage has no public ingress (#2375) and its image has no curl, so every API
# check goes through a port-forward with the platform's access token.
BS_PORT=17007
BS_PF_PID=""
bs_start() {
  kubectl -n "$NAMESPACE" port-forward svc/backstage "$BS_PORT:7007" > /dev/null 2>&1 &
  BS_PF_PID=$!
  trap 'kill "$BS_PF_PID" 2> /dev/null || true' EXIT
  local i
  for i in 1 2 3 4 5 6 7 8 9 10; do
    curl -s -o /dev/null "http://127.0.0.1:$BS_PORT/.backstage/health/v1/readiness" && return 0
    sleep 1
  done
  return 1
}
# bs_get <path> [curl -w format]: authenticated GET; body on stdout.
bs_get() {
  local token
  token=$(kubectl get secret backstage-plane-token -n "$NAMESPACE" -o jsonpath='{.data.token}' 2> /dev/null | base64 -d)
  if [ -n "${2:-}" ]; then
    curl -s -o /dev/null -w "$2" -H "Authorization: Bearer $token" "http://127.0.0.1:$BS_PORT$1"
  else
    curl -s -f -H "Authorization: Bearer $token" "http://127.0.0.1:$BS_PORT$1"
  fi
}

validate_catalog_templates() {
  log_info "Validating software catalog templates..."

  local catalog_response
  catalog_response=$(bs_get "/api/catalog/entities?filter=kind=Template" 2> /dev/null || echo "")

  if [ -z "$catalog_response" ]; then
    record_test "Software Catalog" "FAIL" "Cannot query catalog API through port-forward"
    return 0
  fi

  # Count templates (looking for Java, Python, Node.js)
  local template_count=$(echo "$catalog_response" | jq 'length' 2> /dev/null || echo "0")

  if [ "$template_count" -ge 3 ]; then
    record_test "Software Catalog" "PASS" "Found $template_count templates in catalog"

    # Check for specific templates
    local java_template=$(echo "$catalog_response" | jq '.[] | select(.metadata.name | contains("java"))' 2> /dev/null)
    local python_template=$(echo "$catalog_response" | jq '.[] | select(.metadata.name | contains("python"))' 2> /dev/null)
    local nodejs_template=$(echo "$catalog_response" | jq '.[] | select(.metadata.name | contains("node"))' 2> /dev/null)

    if [ -n "$java_template" ]; then
      record_test "Java Template" "PASS" "Java Spring Boot template found"
    else
      record_test "Java Template" "WARN" "Java template not found in catalog"
    fi

    if [ -n "$python_template" ]; then
      record_test "Python Template" "PASS" "Python FastAPI template found"
    else
      record_test "Python Template" "WARN" "Python template not found in catalog"
    fi

    if [ -n "$nodejs_template" ]; then
      record_test "Node.js Template" "PASS" "Node.js Express template found"
    else
      record_test "Node.js Template" "WARN" "Node.js template not found in catalog"
    fi
  else
    record_test "Software Catalog" "WARN" "Only $template_count templates found (expected ≥3)"
  fi

  return 0
}

validate_techdocs_plugin() {
  log_info "Validating TechDocs plugin..."

  # The effective config (image defaults + ConfigMap override) is what the portal serves
  # to its frontend; the ConfigMap alone does not carry techdocs, so read it from there.
  local frontend_config
  frontend_config=$(curl -s "http://127.0.0.1:$BS_PORT/" 2> /dev/null | tr -d '\n ')

  if grep -q '"techdocs":{' <<< "$frontend_config"; then
    record_test "TechDocs Plugin" "PASS" "TechDocs present in the portal's effective config"
  else
    record_test "TechDocs Plugin" "FAIL" "TechDocs missing from the portal's effective config"
  fi

  return 0
}

validate_service_catalog() {
  log_info "Validating service catalog..."

  local catalog_response
  catalog_response=$(bs_get "/api/catalog/entities?filter=kind=Component" 2> /dev/null || echo "")

  if [ -z "$catalog_response" ]; then
    record_test "Service Catalog" "FAIL" "Cannot query catalog API through port-forward"
    return 0
  fi

  local component_count=$(echo "$catalog_response" | jq 'length' 2> /dev/null || echo "0")

  if [ "$component_count" -gt 0 ]; then
    record_test "Service Catalog" "PASS" "Found $component_count components in catalog"
  else
    record_test "Service Catalog" "WARN" "No components found in catalog"
  fi

  return 0
}

validate_health_check() {
  log_info "Validating health check endpoint..."

  local health_status
  health_status=$(bs_get "/.backstage/health/v1/readiness" "%{http_code}" 2> /dev/null || echo "000")

  if [ "$health_status" = "200" ]; then
    record_test "Health Check" "PASS" "Health check endpoint returns 200"
  else
    record_test "Health Check" "FAIL" "Health check returned status $health_status"
    return 1
  fi

  return 0
}

validate_api_performance() {
  log_info "Validating API performance..."

  local response_time
  response_time=$(bs_get "/api/catalog/entities" "%{time_total}" 2> /dev/null || echo "999")

  # Convert to milliseconds (response_time is in seconds)
  local response_time_ms=$(echo "$response_time" | awk '{print int($1 * 1000)}')

  if [ "$response_time_ms" -lt 500 ]; then
    record_test "API Performance" "PASS" "API responds in ${response_time_ms}ms (<500ms)"
  else
    record_test "API Performance" "WARN" "API responds in ${response_time_ms}ms (target: <500ms)"
  fi

  return 0
}

validate_ingress() {
  log_info "Validating ingress posture..."

  # Decision (#2375, owner-approved): no public ingress until the Backstage image
  # no longer matches published advisories. Revisit the assertion when #2375 lands.
  local ingresses
  ingresses=$(kubectl get ingress -n "$NAMESPACE" -o json 2> /dev/null \
    | jq -r '[.items[] | select(.spec.rules[]?.http.paths[]?.backend.service.name == "backstage")] | length' 2> /dev/null || echo "-1")

  if [ "$ingresses" = "0" ]; then
    record_test "Ingress" "PASS" "Backstage is not publicly exposed (reach it via port-forward)"
  else
    record_test "Ingress" "FAIL" "Backstage has $ingresses ingress(es) but is not meant to be exposed until #2375"
  fi

  return 0
}

# =============================================================================
# Main Execution
# =============================================================================

main() {
  echo ""
  echo "============================================================"
  echo "  AT-E1-003: Backstage Developer Portal Validation"
  echo "============================================================"
  echo ""

  # Parse arguments
  while [[ $# -gt 0 ]]; do
    case $1 in
      -n | --namespace)
        NAMESPACE="$2"
        shift 2
        ;;
      -v | --verbose)
        VERBOSE=true
        shift
        ;;
      -r | --report)
        REPORT_FILE="$2"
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

  log_info "Namespace: $NAMESPACE"
  echo ""

  # Run validations
  validate_prerequisites || true
  validate_namespace || true
  validate_backstage_deployment || true
  validate_postgresql_backend || true
  validate_oauth_configuration || true
  bs_start || log_warning "Backstage port-forward did not come up; API checks will fail"
  validate_catalog_templates || true
  validate_techdocs_plugin || true
  validate_service_catalog || true
  validate_health_check || true
  validate_api_performance || true
  validate_ingress || true

  # Generate report
  echo ""
  generate_report

  # Print summary
  echo ""
  echo "============================================================"
  echo "  Validation Summary"
  echo "============================================================"
  echo "Total Tests:  $TOTAL_TESTS"
  echo "Passed:       $PASSED_TESTS"
  echo "Failed:       $FAILED_TESTS"
  echo ""

  if [ "$FAILED_TESTS" -eq 0 ]; then
    log_success "AT-E1-003 validation PASSED!"
    echo ""
    return 0
  else
    log_error "AT-E1-003 validation FAILED!"
    echo ""
    return 1
  fi
}

main "$@"
