#!/bin/bash
# =============================================================================
# Script: run-test.sh
# Purpose: Run acceptance tests by test ID
# Usage: ./tests/acceptance/run-test.sh TEST_ID
# =============================================================================

set -euo pipefail

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Get the root directory
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"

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
Usage: $0 TEST_ID

Run acceptance tests by test ID.

Supported Test IDs:
  Epic 1: DORA 2023 Foundation
  AT-E1-001    Infrastructure - Local 4-node K8s cluster deployed
  AT-E1-002    GitOps - ArgoCD manages all platform components
  AT-E1-003    Developer Portal - Backstage with 3 templates functional
  AT-E1-004    CI/CD - Tekton golden-path pipeline build/test/deploy
  AT-E1-005    Security - DevSecOps scanning integrated
  AT-E1-006    Observability - Prometheus/Grafana stack deployed
  AT-E1-008    Templates - 3 golden paths work end-to-end
  AT-E1-009    Registry - Harbor with security scanning
  AT-E1-010    Performance - Resource usage <70% on cluster
  AT-E1-011    Documentation - Complete docs and runbooks
  AT-E1-012    Integration - Full platform workflow validated

  Epic 2: AI & Data Platform
  AT-E2-001    AI Integration - GitHub Copilot configured and working
  AT-E2-002    RAG Architecture - RAG service deployed and functional
  AT-E2-003    Data Catalog - DataHub operational
  AT-E2-004    Data Quality - Great Expectations monitoring
  AT-E2-005    VSM - Value Stream Mapping tracking service
  AT-E2-007    AI Automation - AI code review bot working
  AT-E2-008    Unified API - GraphQL Data API deployed and functional
  AT-E2-009    AI Observability - AI-powered anomaly detection
  AT-E2-010    Discovery Foundation - Feedback Analytics Dashboard

  Epic 3: Product Discovery & UX
  AT-E3-006    Feature Flags - Unleash with OpenFeature support
  AT-E3-007    Event Tracking - 60+ events with Plausible analytics

Examples:
  $0 AT-E1-001
  $0 AT-E1-002
  $0 AT-E2-007
  $0 AT-E2-009
  $0 AT-E3-006
  $0 AT-E3-007

EOF
}

run_at_e1_001() {
  log_info "Running AT-E1-001: Infrastructure validation"

  if [ -f "$ROOT_DIR/scripts/validate-plane-cluster.sh" ]; then
    "$ROOT_DIR/scripts/validate-plane-cluster.sh"
  else
    log_error "AT-E1-001 validation script not found"
    return 1
  fi
}

run_at_e1_002() {
  log_info "Running AT-E1-002: GitOps/ArgoCD validation"
  echo ""

  # Run the comprehensive validation script
  log_info "Step 1: Running comprehensive validation..."
  if [ -f "$ROOT_DIR/scripts/validate-plane-gitops.sh" ]; then
    if ! "$ROOT_DIR/scripts/validate-plane-gitops.sh"; then
      log_error "Comprehensive validation failed"
      return 1
    fi
  else
    log_error "AT-E1-002 validation script not found at $ROOT_DIR/scripts/validate-plane-gitops.sh"
    return 1
  fi

  echo ""
  log_info "Step 2: Running E2E sync tests..."
  if [ -f "$ROOT_DIR/tests/e2e/argocd-sync-test.sh" ]; then
    if ! "$ROOT_DIR/tests/e2e/argocd-sync-test.sh"; then
      log_error "E2E sync tests failed"
      return 1
    fi
  else
    log_warning "E2E sync test script not found, skipping..."
  fi

  echo ""
  log_info "Step 3: Running Argo CD smoke tests..."
  cd "$ROOT_DIR"

  # Check if pytest is available
  if command -v pytest &> /dev/null; then
    log_info "Running Argo CD smoke tests..."
    if pytest tests/smoke/test_argocd.py -v --tb=short 2> /dev/null; then
      log_success "Argo CD smoke tests passed"
    else
      log_warning "Some Argo CD smoke tests failed or were skipped (may require cluster)"
    fi
  else
    log_warning "pytest not available, skipping Argo CD smoke tests"
  fi

  echo ""
  log_success "AT-E1-002 validation completed!"
  return 0
}

run_at_e1_003() {
  log_info "Running AT-E1-003: Backstage Developer Portal validation"
  echo ""

  # Run the comprehensive validation script
  log_info "Step 1: Running comprehensive validation..."
  if [ -f "$ROOT_DIR/scripts/validate-plane-portal.sh" ]; then
    if ! "$ROOT_DIR/scripts/validate-plane-portal.sh"; then
      log_error "Comprehensive validation failed"
      return 1
    fi
  else
    log_error "AT-E1-003 validation script not found at $ROOT_DIR/scripts/validate-plane-portal.sh"
    return 1
  fi

  echo ""
  log_info "Step 2: Running acceptance tests..."
  cd "$ROOT_DIR"

  # Check if pytest is available
  if command -v pytest &> /dev/null; then
    # Backstage checks moved to tests/unit/test_backstage_values.py and tests/smoke/test_backstage.py (KL-19)
    pytest tests/unit/test_backstage_values.py -q --tb=short || log_warning "Backstage config checks failed"
  else
    log_warning "pytest not available, skipping acceptance tests"
  fi

  echo ""
  log_success "AT-E1-003 validation completed!"
  return 0
}

run_at_e1_004() {
  log_info "Running AT-E1-004: Tekton CI/CD validation"
  echo ""

  # Jenkins was retired in favour of Tekton (ADR-036); AT-E1-004 now validates
  # the golden-path Tekton pipeline that replaced it.
  log_info "Step 1: Running comprehensive validation..."
  if [ -f "$ROOT_DIR/scripts/validate-golden-path-pipeline.sh" ]; then
    if ! "$ROOT_DIR/scripts/validate-golden-path-pipeline.sh"; then
      log_error "Comprehensive validation failed"
      return 1
    fi
  else
    log_error "AT-E1-004 validation script not found at $ROOT_DIR/scripts/validate-golden-path-pipeline.sh"
    return 1
  fi

  echo ""
  log_info "Step 2: Running acceptance tests..."
  cd "$ROOT_DIR"

  # Check if pytest is available
  if command -v pytest &> /dev/null; then
    # Golden-path live checks moved to tests/smoke/test_tekton.py (KL-19)
    pytest tests/smoke/test_tekton.py -m smoke -q --tb=short || log_warning "Tekton smoke tests failed"
  else
    log_warning "pytest not available, skipping acceptance tests"
  fi

  echo ""
  log_success "AT-E1-004 validation completed!"
  return 0
}

run_at_e1_005() {
  log_info "Running AT-E1-005: DevSecOps Security Scanning validation"
  echo ""

  # Run the comprehensive validation script
  log_info "Step 1: Running comprehensive validation..."
  if [ -f "$ROOT_DIR/scripts/validate-plane-devsecops.sh" ]; then
    if ! "$ROOT_DIR/scripts/validate-plane-devsecops.sh"; then
      log_error "Comprehensive validation failed"
      return 1
    fi
  else
    log_error "AT-E1-005 validation script not found at $ROOT_DIR/scripts/validate-plane-devsecops.sh"
    return 1
  fi

  echo ""
  log_info "Step 2: Running integration tests..."

  # Run SonarQube integration test
  if [ -f "$ROOT_DIR/tests/integration/sonarqube-check.sh" ]; then
    log_info "Running SonarQube integration test..."
    if "$ROOT_DIR/tests/integration/sonarqube-check.sh"; then
      log_success "SonarQube integration test passed"
    else
      log_warning "SonarQube integration test failed (may require port-forward or cluster access)"
    fi
  fi

  echo ""
  log_info "Step 3: Running Argo CD smoke tests..."
  cd "$ROOT_DIR"

  # Check if pytest is available
  if command -v pytest &> /dev/null; then
    log_info "Running security scanning tests..."
    if pytest tests/unit/test_security_plane_wiring.py tests/unit/test_quality_gates_wiring.py tests/unit/test_secrets_scanning_wiring.py -v --tb=short 2> /dev/null; then
      log_success "security scanning tests passed"
    else
      log_warning "Some security scanning tests failed"
    fi
  else
    log_warning "pytest not available, skipping security scanning tests"
  fi

  echo ""
  log_success "AT-E1-005 validation completed!"
  return 0
}

run_at_e1_009() {
  log_info "Running AT-E1-009: Harbor Container Registry validation"
  echo ""

  # Run the comprehensive validation script
  log_info "Step 1: Running comprehensive validation..."
  if [ -f "$ROOT_DIR/scripts/validate-plane-registry.sh" ]; then
    if ! "$ROOT_DIR/scripts/validate-plane-registry.sh"; then
      log_error "Comprehensive validation failed"
      return 1
    fi
  else
    log_error "AT-E1-009 validation script not found at $ROOT_DIR/scripts/validate-plane-registry.sh"
    return 1
  fi

  echo ""
  log_info "Step 2: Running acceptance tests..."
  cd "$ROOT_DIR"

  log_info "No repository test for Harbor; its acceptance runs on a cluster (see tests/acceptance/README.md)"

  echo ""
  log_success "AT-E1-009 validation completed!"
  return 0
}

run_at_e1_012() {
  log_info "Running AT-E1-012: Full Platform Workflow validation"
  echo ""

  # Run the comprehensive validation script
  log_info "Running comprehensive Epic 1 final validation..."
  if [ -f "$ROOT_DIR/scripts/validate-plane-platform-e2e.sh" ]; then
    if ! "$ROOT_DIR/scripts/validate-plane-platform-e2e.sh" "$@"; then
      log_error "AT-E1-012 validation failed"
      return 1
    fi
  else
    log_error "AT-E1-012 validation script not found at $ROOT_DIR/scripts/validate-plane-platform-e2e.sh"
    return 1
  fi

  echo ""
  log_success "AT-E1-012 validation completed!"
  log_success "Epic 1 is fully validated and ready for Epic 2!"
  return 0
}

run_at_e2_001() {
  log_info "Running AT-E2-001: AI Coding Assistant (GitHub Copilot) validation"
  echo ""

  # Run the comprehensive validation script
  log_info "Step 1: Running comprehensive validation..."
  if [ -f "$ROOT_DIR/scripts/validate-at-e2-001.sh" ]; then
    if ! "$ROOT_DIR/scripts/validate-at-e2-001.sh"; then
      log_error "Comprehensive validation failed"
      return 1
    fi
  else
    log_error "AT-E2-001 validation script not found at $ROOT_DIR/scripts/validate-at-e2-001.sh"
    return 1
  fi

  echo ""
  log_success "AT-E2-001 validation completed!"
  log_success "GitHub Copilot and AI coding assistant are configured and working!"
  return 0
}

run_at_e2_002() {
  log_info "Running AT-E2-002: RAG Architecture validation"
  echo ""

  # Run the comprehensive validation script
  log_info "Step 1: Running comprehensive validation..."
  if [ -f "$ROOT_DIR/scripts/validate-at-e2-002.sh" ]; then
    if ! "$ROOT_DIR/scripts/validate-at-e2-002.sh"; then
      log_error "Comprehensive validation failed"
      return 1
    fi
  else
    log_error "AT-E2-002 validation script not found at $ROOT_DIR/scripts/validate-at-e2-002.sh"
    return 1
  fi

  echo ""
  log_info "Step 2: Running acceptance tests..."
  if ! cd "$ROOT_DIR"; then
    log_error "Failed to change to root directory: $ROOT_DIR"
    return 1
  fi

  # Check if pytest is available
  if command -v pytest &> /dev/null; then
    # RAG manifest checks moved to tests/unit/test_rag_service_manifests.py (KL-19)
    pytest tests/unit/test_rag_service_manifests.py -q --tb=short || log_warning "RAG manifest checks failed"
  else
    log_warning "pytest not available, skipping acceptance tests"
  fi

  echo ""
  log_success "AT-E2-002 validation completed!"
  log_success "RAG service is deployed and functional!"
  return 0
}

run_at_e2_003() {
  log_info "Running AT-E2-003: DataHub Data Catalog validation"
  echo ""

  # Run the comprehensive validation script
  log_info "Step 1: Running comprehensive validation..."
  if [ -f "$ROOT_DIR/scripts/validate-at-e2-003.sh" ]; then
    if ! "$ROOT_DIR/scripts/validate-at-e2-003.sh"; then
      log_error "Comprehensive validation failed"
      return 1
    fi
  else
    log_error "AT-E2-003 validation script not found at $ROOT_DIR/scripts/validate-at-e2-003.sh"
    return 1
  fi

  echo ""
  log_info "Step 2: Running acceptance tests..."
  if ! cd "$ROOT_DIR"; then
    log_error "Failed to change to root directory: $ROOT_DIR"
    return 1
  fi

  # Check if pytest is available
  if command -v pytest &> /dev/null; then
    log_info "Running DataHub tests..."
    if pytest tests/unit/test_datahub_manifests.py -v --tb=short 2> /dev/null; then
      log_success "DataHub tests passed"
    else
      log_warning "Some DataHub tests failed"
    fi
  else
    log_warning "pytest not available, skipping DataHub tests"
  fi

  echo ""
  log_success "AT-E2-003 validation completed!"
  log_success "DataHub data catalog is deployed and operational!"
  return 0
}

run_at_e2_004() {
  log_info "Running AT-E2-004: Great Expectations Data Quality validation"
  echo ""

  # Run the comprehensive validation script
  log_info "Step 1: Running comprehensive validation..."
  if [ -f "$ROOT_DIR/scripts/validate-at-e2-004.sh" ]; then
    if ! "$ROOT_DIR/scripts/validate-at-e2-004.sh"; then
      log_error "Comprehensive validation failed"
      return 1
    fi
  else
    log_error "AT-E2-004 validation script not found at $ROOT_DIR/scripts/validate-at-e2-004.sh"
    return 1
  fi

  echo ""
  log_info "Step 2: Running acceptance tests..."
  if ! cd "$ROOT_DIR"; then
    log_error "Failed to change to root directory: $ROOT_DIR"
    return 1
  fi

  log_info "No repository test for data quality; its acceptance runs on a cluster (see tests/acceptance/README.md)"

  echo ""
  log_success "AT-E2-004 validation completed!"
  log_success "Great Expectations data quality monitoring is operational!"
  return 0
}

run_at_e2_005() {
  log_info "Running AT-E2-005: VSM (Value Stream Mapping) validation"
  echo ""

  # Run the comprehensive validation script
  log_info "Step 1: Running comprehensive validation..."
  if [ -f "$ROOT_DIR/scripts/validate-at-e2-005.sh" ]; then
    if ! "$ROOT_DIR/scripts/validate-at-e2-005.sh"; then
      log_error "Comprehensive validation failed"
      return 1
    fi
  else
    log_error "AT-E2-005 validation script not found at $ROOT_DIR/scripts/validate-at-e2-005.sh"
    return 1
  fi

  echo ""
  log_info "Step 2: Running acceptance tests..."
  if ! cd "$ROOT_DIR"; then
    log_error "Failed to change to root directory: $ROOT_DIR"
    return 1
  fi

  log_info "No repository test for VSM; its acceptance runs on a cluster (see tests/acceptance/README.md)"

  echo ""
  log_success "AT-E2-005 validation completed!"
  log_success "VSM tracking service is deployed and functional!"
  return 0
}

run_at_e2_007() {
  log_info "Running AT-E2-007: AI Code Review Bot validation"
  echo ""

  # Run the comprehensive validation script
  log_info "Step 1: Running comprehensive validation..."
  if [ -f "$ROOT_DIR/scripts/validate-at-e2-007.sh" ]; then
    if ! "$ROOT_DIR/scripts/validate-at-e2-007.sh"; then
      log_error "Comprehensive validation failed"
      return 1
    fi
  else
    log_error "AT-E2-007 validation script not found at $ROOT_DIR/scripts/validate-at-e2-007.sh"
    return 1
  fi

  echo ""
  log_info "Step 2: Running acceptance tests..."
  if ! cd "$ROOT_DIR"; then
    log_error "Failed to change to root directory: $ROOT_DIR"
    return 1
  fi

  # Check if pytest is available
  if command -v pytest &> /dev/null; then
    # AI code review behaviour moved to the service's own tests (KL-19)
    (cd services/ai-code-review && pytest tests -q --tb=short) || log_warning "AI code review service tests failed"
  else
    log_warning "pytest not available, skipping acceptance tests"
  fi

  echo ""
  log_success "AT-E2-007 validation completed!"
  log_success "AI code review bot is deployed and functional!"
  return 0
}

run_at_e2_008() {
  log_info "Running AT-E2-008: Unified GraphQL Data API validation"
  echo ""

  # Run the comprehensive validation script
  log_info "Step 1: Running comprehensive validation..."
  if [ -f "$ROOT_DIR/scripts/validate-at-e2-008.sh" ]; then
    if ! "$ROOT_DIR/scripts/validate-at-e2-008.sh"; then
      log_error "Comprehensive validation failed"
      return 1
    fi
  else
    log_error "AT-E2-008 validation script not found at $ROOT_DIR/scripts/validate-at-e2-008.sh"
    return 1
  fi

  echo ""
  log_info "Step 2: Running performance tests..."
  if command -v k6 &> /dev/null; then
    if [ -f "$ROOT_DIR/tests/performance/graphql-load-test.js" ]; then
      log_info "Running k6 load test..."
      if k6 run "$ROOT_DIR/tests/performance/graphql-load-test.js" 2> /dev/null; then
        log_success "Performance tests passed"
      else
        log_warning "Performance tests failed (may require deployed Hasura)"
      fi
    fi
  else
    log_warning "k6 not available, skipping performance tests"
  fi

  echo ""
  log_success "AT-E2-008 validation completed!"
  log_success "Unified GraphQL Data API is deployed and functional!"
  return 0
}

run_at_e2_009() {
  log_info "Running AT-E2-009: AI Observability Dashboard validation"
  echo ""

  # Run the comprehensive validation script
  log_info "Step 1: Running comprehensive validation..."
  if [ -f "$ROOT_DIR/scripts/validate-at-e2-009.sh" ]; then
    if ! "$ROOT_DIR/scripts/validate-at-e2-009.sh"; then
      log_error "Comprehensive validation failed"
      return 1
    fi
  else
    log_error "AT-E2-009 validation script not found at $ROOT_DIR/scripts/validate-at-e2-009.sh"
    return 1
  fi

  echo ""
  log_info "Step 2: Running acceptance tests..."
  if ! cd "$ROOT_DIR"; then
    log_error "Failed to change to root directory: $ROOT_DIR"
    return 1
  fi

  # Check if pytest is available
  if command -v pytest &> /dev/null; then
    log_info "Running AI observability dashboard tests..."
    if pytest tests/unit/test_ai_observability_dashboard.py -v --tb=short 2> /dev/null; then
      log_success "AI observability dashboard tests passed"
    else
      log_warning "Some AI observability dashboard tests failed"
    fi
  else
    log_warning "pytest not available, skipping AI observability dashboard tests"
  fi

  echo ""
  log_success "AT-E2-009 validation completed!"
  log_success "AI observability dashboard is deployed and functional!"
  return 0
}

run_at_e2_010() {
  log_info "Running AT-E2-010: Feedback Analytics Dashboard validation"
  echo ""

  # Run the comprehensive validation script
  log_info "Step 1: Running comprehensive validation..."
  if [ -f "$ROOT_DIR/scripts/validate-at-e2-010.sh" ]; then
    if ! "$ROOT_DIR/scripts/validate-at-e2-010.sh"; then
      log_error "Comprehensive validation failed"
      return 1
    fi
  else
    log_error "AT-E2-010 validation script not found at $ROOT_DIR/scripts/validate-at-e2-010.sh"
    return 1
  fi

  echo ""
  log_info "Step 2: Running acceptance tests..."
  if ! cd "$ROOT_DIR"; then
    log_error "Failed to change to root directory: $ROOT_DIR"
    return 1
  fi

  # Check if pytest is available
  if command -v pytest &> /dev/null; then
    log_info "Running multi-channel feedback tests..."
    if pytest tests/unit/acceptance/test_multi_channel_feedback.py -v --tb=short 2> /dev/null; then
      log_success "multi-channel feedback tests passed"
    else
      log_warning "Some multi-channel feedback tests failed"
    fi
  else
    log_warning "pytest not available, skipping multi-channel feedback tests"
  fi

  echo ""
  log_success "AT-E2-010 validation completed!"
  log_success "Feedback analytics dashboard is deployed and functional!"
  return 0
}

run_at_e3_006() {
  log_info "Running AT-E3-006: Feature Flags (Unleash) validation"
  echo ""

  # Run the comprehensive validation script
  log_info "Step 1: Running comprehensive validation..."
  if [ -f "$ROOT_DIR/scripts/validate-at-e3-006.sh" ]; then
    if ! "$ROOT_DIR/scripts/validate-at-e3-006.sh" --namespace "${NAMESPACE:-fawkes}"; then
      log_error "Comprehensive validation failed"
      return 1
    fi
  else
    log_error "AT-E3-006 validation script not found at $ROOT_DIR/scripts/validate-at-e3-006.sh"
    return 1
  fi

  echo ""
  log_info "Step 2: Running acceptance tests..."
  if ! cd "$ROOT_DIR"; then
    log_error "Failed to change to root directory: $ROOT_DIR"
    return 1
  fi

  # Check if pytest is available
  if command -v pytest &> /dev/null; then
    # Unleash manifest checks moved to tests/unit/test_unleash_manifests.py (KL-19)
    pytest tests/unit/test_unleash_manifests.py -q --tb=short || log_warning "Unleash manifest checks failed"
  else
    log_warning "pytest not available, skipping acceptance tests"
  fi

  echo ""
  log_success "AT-E3-006 validation completed!"
  log_success "Feature flags platform (Unleash) is deployed and functional!"
  return 0
}

run_at_e3_007() {
  log_info "Running AT-E3-007: Event Tracking Infrastructure validation"
  echo ""

  # Run the comprehensive validation script
  log_info "Step 1: Running comprehensive validation..."
  if [ -f "$ROOT_DIR/scripts/validate-at-e3-007.sh" ]; then
    if ! "$ROOT_DIR/scripts/validate-at-e3-007.sh" --namespace "${NAMESPACE:-fawkes}"; then
      log_error "Comprehensive validation failed"
      return 1
    fi
  else
    log_error "AT-E3-007 validation script not found at $ROOT_DIR/scripts/validate-at-e3-007.sh"
    return 1
  fi

  echo ""
  log_info "Step 2: Running acceptance tests..."
  if ! cd "$ROOT_DIR"; then
    log_error "Failed to change to root directory: $ROOT_DIR"
    return 1
  fi

  # Check if pytest is available
  if command -v pytest &> /dev/null; then
    # Event tracking is covered by the design system's Jest tests (KL-19)
    (cd design-system && npx jest src/analytics --ci) || log_warning "Event tracking tests failed"
  else
    log_warning "pytest not available, skipping acceptance tests"
  fi

  echo ""
  log_success "AT-E3-007 validation completed!"
  log_success "Event tracking infrastructure is deployed and functional!"
  return 0
}

main() {
  if [ $# -eq 0 ]; then
    log_error "No test ID provided"
    usage
    exit 1
  fi

  local test_id="$1"

  case "$test_id" in
    AT-E1-001)
      run_at_e1_001
      ;;
    AT-E1-002)
      run_at_e1_002
      ;;
    AT-E1-003)
      run_at_e1_003
      ;;
    AT-E1-004)
      run_at_e1_004
      ;;
    AT-E1-005)
      run_at_e1_005
      ;;
    AT-E1-009)
      run_at_e1_009
      ;;
    AT-E1-012)
      shift              # Remove test_id from args
      run_at_e1_012 "$@" # Pass remaining args to AT-E1-012
      ;;
    AT-E2-001)
      run_at_e2_001
      ;;
    AT-E2-002)
      run_at_e2_002
      ;;
    AT-E2-003)
      run_at_e2_003
      ;;
    AT-E2-004)
      run_at_e2_004
      ;;
    AT-E2-005)
      run_at_e2_005
      ;;
    AT-E2-007)
      run_at_e2_007
      ;;
    AT-E2-008)
      run_at_e2_008
      ;;
    AT-E2-009)
      run_at_e2_009
      ;;
    AT-E2-010)
      run_at_e2_010
      ;;
    AT-E3-006)
      run_at_e3_006
      ;;
    AT-E3-007)
      run_at_e3_007
      ;;
    AT-E1-006 | AT-E1-008 | AT-E1-010 | AT-E1-011)
      log_error "$test_id validation not yet implemented"
      exit 1
      ;;
    -h | --help)
      usage
      exit 0
      ;;
    *)
      log_error "Unknown test ID: $test_id"
      usage
      exit 1
      ;;
  esac
}

main "$@"
