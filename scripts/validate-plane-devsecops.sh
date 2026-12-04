#!/bin/bash
# =============================================================================
# Script: validate-plane-devsecops.sh
# Purpose: Validate AT-E1-005 acceptance criteria for DevSecOps security scanning
# Usage: ./scripts/validate-plane-devsecops.sh [--namespace NAMESPACE]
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
REPORT_FILE="reports/at-e1-005-validation-$(date +%Y%m%d-%H%M%S).json"
REPORT_DIR="reports"
SONARQUBE_URL="http://sonarqube.127.0.0.1.nip.io"
JENKINS_URL="http://jenkins.127.0.0.1.nip.io"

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

Validate AT-E1-005 acceptance criteria for DevSecOps security scanning.

OPTIONS:
    -n, --namespace         Namespace (default: $NAMESPACE)
    -v, --verbose           Verbose output
    -r, --report            Report file path (default: $REPORT_FILE)
    -s, --sonarqube-url     SonarQube URL (default: $SONARQUBE_URL)
    -j, --jenkins-url       Jenkins URL (default: $JENKINS_URL)
    -h, --help              Show this help message

ENVIRONMENT VARIABLES:
    NAMESPACE               Override default namespace
    SONARQUBE_URL           Override SonarQube URL
    JENKINS_URL             Override Jenkins URL

ACCEPTANCE CRITERIA:
    - SonarQube deployed and integrated with Jenkins
    - Trivy scanning all container images
    - git-secrets or TruffleHog in pipelines
    - Quality gates enforced (fail on high/critical)
    - Security scan results in Backstage
    - No critical/high vulnerabilities in platform components
    - SBOM generation for all images (Syft)
    - Security policy-as-code (OPA/Kyverno) deployed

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
  else
    FAILED_TESTS=$((FAILED_TESTS + 1))
    log_error "$test_name: $message"
  fi

  # Escape JSON special characters
  local escaped_name=$(echo "$test_name" | sed 's/\\/\\\\/g; s/"/\\"/g')
  local escaped_message=$(echo "$message" | sed 's/\\/\\\\/g; s/"/\\"/g')

  TEST_RESULTS+=("{\"name\":\"$escaped_name\",\"status\":\"$status\",\"message\":\"$escaped_message\"}")
}

generate_report() {
  mkdir -p "$REPORT_DIR"

  local status="FAILED"
  if [ "$FAILED_TESTS" -eq 0 ]; then
    status="PASSED"
  fi

  # Build tests JSON array
  local tests_json=""
  if [ ${#TEST_RESULTS[@]} -gt 0 ]; then
    tests_json=$(printf '%s\n' "${TEST_RESULTS[@]}" | paste -sd ',' -)
  fi

  cat > "$REPORT_FILE" << EOF
{
  "test_id": "AT-E1-005",
  "test_name": "DevSecOps Security Scanning Validation",
  "timestamp": "$(date -u +%Y-%m-%dT%H:%M:%SZ)",
  "status": "$status",
  "summary": {
    "total": $TOTAL_TESTS,
    "passed": $PASSED_TESTS,
    "failed": $FAILED_TESTS
  },
  "tests": [
    $tests_json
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

  # Check jq (optional but helpful)
  if ! command -v jq &> /dev/null; then
    log_warning "jq not found - some tests may be limited"
  fi

  record_test "Prerequisites" "PASS" "kubectl available"

  # Check cluster access
  if ! kubectl cluster-info &> /dev/null; then
    record_test "Cluster Access" "FAIL" "Cannot access Kubernetes cluster"
    return 1
  fi
  record_test "Cluster Access" "PASS" "Cluster accessible"
}

validate_namespace() {
  log_info "Checking namespace '$NAMESPACE'..."

  if kubectl get namespace "$NAMESPACE" &> /dev/null; then
    local status=$(kubectl get namespace "$NAMESPACE" -o jsonpath='{.status.phase}')
    if [ "$status" = "Active" ]; then
      record_test "Namespace" "PASS" "Namespace $NAMESPACE is Active"
    else
      record_test "Namespace" "FAIL" "Namespace $NAMESPACE status: $status"
      return 1
    fi
  else
    record_test "Namespace" "FAIL" "Namespace $NAMESPACE does not exist"
    return 1
  fi
}

# The golden path runs its security gates inside the Tekton pipeline: SonarCloud
# (quality gate), Trivy (CRITICAL/HIGH fails the build), SBOM and cosign signing.
# Self-hosted SonarQube, Trivy-in-Harbor and Jenkins are not part of the dev cluster.
PIPELINE="${PIPELINE:-python-fawkes-path-pipeline}"

pipeline_json() { kubectl get pipeline "$PIPELINE" -n "$NAMESPACE" -o json 2> /dev/null; }

validate_pipeline_gate() {
  # $1 name, $2 jq task selector, $3 jq/grep-able evidence expression on the pipeline JSON, $4 evidence text
  local name="$1" task="$2" evidence="$3" text="$4" pj
  pj=$(pipeline_json) || true
  if [ -z "$pj" ]; then
    record_test "$name" "FAIL" "Pipeline $PIPELINE not found in $NAMESPACE"
    return 1
  fi
  if ! echo "$pj" | jq -e --arg t "$task" '.spec.tasks[] | select(.name == $t)' > /dev/null; then
    record_test "$name" "FAIL" "Pipeline task '$task' missing"
    return 1
  fi
  if echo "$pj" | grep -qF -- "$evidence"; then
    record_test "$name" "PASS" "$text"
  else
    record_test "$name" "FAIL" "Task '$task' present but '$evidence' not found"
    return 1
  fi
}

validate_security_gates() {
  log_info "Validating pipeline security gates ($PIPELINE)..."
  validate_pipeline_gate "SAST Quality Gate (SonarCloud)" sonar-scan "sonar.qualitygate.wait=true" "sonar-scan waits for the quality gate" || true
  validate_pipeline_gate "Container Scan Gate (Trivy)" scan-image "--exit-code 1" "scan-image fails the build on findings" || true
  validate_pipeline_gate "Container Scan Severity (Trivy)" scan-image "CRITICAL,HIGH" "scan-image gates on CRITICAL,HIGH" || true
  validate_pipeline_gate "SBOM Generation" sign-and-sbom "sbom" "sign-and-sbom produces an SBOM" || true
  validate_pipeline_gate "Image Signing (cosign)" sign-and-sbom "cosign" "sign-and-sbom signs the image with cosign" || true
}

validate_security_secrets() {
  log_info "Validating security credentials..."
  local s
  for s in sonarqube-scan-token cosign-signing-key; do
    if kubectl get secret "$s" -n "$NAMESPACE" &> /dev/null; then
      record_test "Secret $s" "PASS" "Secret $s exists"
    else
      record_test "Secret $s" "FAIL" "Secret $s not found in $NAMESPACE"
    fi
  done
}

validate_pipeline_succeeds() {
  log_info "Validating the gates pass end to end..."
  local n
  n=$(kubectl get pipelinerun -n "$NAMESPACE" -l "tekton.dev/pipeline=$PIPELINE" \
    -o jsonpath='{range .items[*]}{.status.conditions[0].reason}{"\n"}{end}' 2> /dev/null | grep -c '^Succeeded$' || true)
  if [ "${n:-0}" -ge 1 ]; then
    record_test "Pipeline Run" "PASS" "$n successful PipelineRun(s) passed every gate"
  else
    record_test "Pipeline Run" "FAIL" "No successful PipelineRun of $PIPELINE"
  fi
}

validate_secrets_scanning() {
  log_info "Validating secrets scanning..."
  # Secrets scanning is a repository gate (pre-commit and CI), not a pipeline task.
  local repo
  repo="$(cd "$(dirname "$0")/.." && pwd)"
  if grep -q "gitleaks" "$repo/.pre-commit-config.yaml" && grep -rqi "gitleaks" "$repo/.github/workflows"; then
    record_test "Secrets Scanning" "PASS" "gitleaks runs in pre-commit and CI"
  else
    record_test "Secrets Scanning" "FAIL" "gitleaks missing from pre-commit or CI workflows"
  fi
}

validate_security_documentation() {
  log_info "Checking security scanning documentation..."

  # Check for security documentation
  if [ -f "docs/how-to/security/quality-gates-configuration.md" ]; then
    record_test "Quality Gates Documentation" "PASS" "Quality gates configuration documentation exists"
  else
    record_test "Quality Gates Documentation" "WARN" "Quality gates configuration documentation not found"
  fi

  # Check Trivy documentation
  if [ -f "platform/apps/trivy/README.md" ]; then
    record_test "Trivy Documentation" "PASS" "Trivy documentation exists"
  else
    record_test "Trivy Documentation" "WARN" "Trivy documentation not found"
  fi

  # Check SonarQube documentation
  if [ -f "platform/apps/sonarqube/README.md" ]; then
    record_test "SonarQube Documentation" "PASS" "SonarQube documentation exists"
  else
    record_test "SonarQube Documentation" "WARN" "SonarQube documentation not found"
  fi
}

validate_security_policy() {
  log_info "Checking security policy-as-code deployment..."

  # Check for OPA/Gatekeeper
  if kubectl get pods -n gatekeeper-system &> /dev/null 2>&1 \
    || kubectl get constrainttemplates &> /dev/null 2>&1; then
    record_test "Policy-as-Code (OPA)" "PASS" "OPA Gatekeeper deployed"
  elif [ -n "$(kubectl get pods -n "$NAMESPACE" -l app=opa -o name 2> /dev/null)" ]; then
    record_test "Policy-as-Code (OPA)" "PASS" "OPA deployed"
  else
    # Check for Kyverno
    if kubectl get pods -n kyverno &> /dev/null 2>&1 \
      || kubectl get clusterpolicies &> /dev/null 2>&1; then
      record_test "Policy-as-Code (Kyverno)" "PASS" "Kyverno deployed"
    else
      record_test "Policy-as-Code" "WARN" "Neither OPA nor Kyverno found (optional for AT-E1-005)"
    fi
  fi
}

validate_bdd_tests() {
  log_info "Checking BDD test coverage for security scanning..."

  # Check for security-related BDD tests
  if [ -f "tests/bdd/features/security-quality-gates.feature" ]; then
    record_test "BDD Tests (Quality Gates)" "PASS" "Security quality gates BDD tests exist"
  else
    record_test "BDD Tests (Quality Gates)" "WARN" "Security quality gates BDD tests not found"
  fi

  if [ -f "tests/bdd/features/secrets-scanning.feature" ]; then
    record_test "BDD Tests (Secrets)" "PASS" "Secrets scanning BDD tests exist"
  else
    record_test "BDD Tests (Secrets)" "WARN" "Secrets scanning BDD tests not found"
  fi
}

# =============================================================================
# Main Execution
# =============================================================================

parse_args() {
  while [[ $# -gt 0 ]]; do
    case "$1" in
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
      -s | --sonarqube-url)
        SONARQUBE_URL="$2"
        shift 2
        ;;
      -j | --jenkins-url)
        JENKINS_URL="$2"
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
}

main() {
  parse_args "$@"

  echo ""
  log_info "=============================================="
  log_info "AT-E1-005: DevSecOps Security Scanning Validation"
  log_info "=============================================="
  log_info "Namespace: $NAMESPACE"
  echo ""

  # Run all validations
  validate_prerequisites || true
  validate_namespace || true
  validate_security_gates
  validate_security_secrets
  validate_pipeline_succeeds
  validate_secrets_scanning || true
  validate_security_documentation || true
  validate_security_policy || true
  validate_bdd_tests || true

  echo ""
  log_info "=============================================="
  log_info "Validation Summary"
  log_info "=============================================="
  log_info "Total Tests: $TOTAL_TESTS"
  log_success "Passed: $PASSED_TESTS"
  log_error "Failed: $FAILED_TESTS"
  echo ""

  # Generate report
  generate_report

  # Exit with appropriate code
  if [ "$FAILED_TESTS" -eq 0 ]; then
    log_success "AT-E1-005 validation PASSED!"
    exit 0
  else
    log_error "AT-E1-005 validation FAILED!"
    exit 1
  fi
}

main "$@"
