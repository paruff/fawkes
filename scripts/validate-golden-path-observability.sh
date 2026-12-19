#!/bin/bash
# =============================================================================
# Script: validate-golden-path-observability.sh
# Purpose: Validate the Observability plane of the python-fawkes-path golden path
#          (#1751 Phase 3): python-fawkes-path's OTEL traces actually reach Tempo,
#          its Prometheus metrics actually reach Prometheus, the OpenTelemetry
#          Collector is healthy, and Loki (log backend) is reachable and
#          ready - not just that the pods are Running.
# Usage: ./scripts/validate-golden-path-observability.sh [--namespace NS]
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

# The golden-path workload runs in staging and prod, not in fawkes (#3053); the other namespaces are platform.
NAMESPACE="${WORKLOAD_NAMESPACE:-staging}"
MONITORING_NAMESPACE="${MONITORING_NAMESPACE:-monitoring}"
LOGGING_NAMESPACE="${LOGGING_NAMESPACE:-logging}"
SERVICE_NAME="$GOLDEN_PATH_SERVICE"
OTEL_LABEL_SELECTOR="app.kubernetes.io/name=opentelemetry-collector"
LOKI_SERVICE="${LOKI_SERVICE:-loki}"
REPORT_FILE="reports/golden-path-observability-${GOLDEN_PATH_SERVICE}-validation-$(date +%Y%m%d-%H%M%S).json"
REPORT_DIR="reports"

TOTAL_TESTS=0
PASSED_TESTS=0
FAILED_TESTS=0
declare -a TEST_RESULTS=()
PF_PID=""

log_info() { echo -e "${BLUE}[INFO]${NC} $1"; }
log_success() { echo -e "${GREEN}[✓]${NC} $1"; }
log_error() { echo -e "${RED}[✗]${NC} $1"; }
log_warning() { echo -e "${YELLOW}[!]${NC} $1"; }

usage() {
  cat << EOF
Usage: $0 [OPTIONS]

Validate the Observability plane: real traces for $GOLDEN_PATH_SERVICE reach
Tempo and real metrics reach Prometheus.

OPTIONS:
    -n, --namespace NAMESPACE     Workload namespace (default: $NAMESPACE)
    -m, --monitoring-ns NAMESPACE Monitoring namespace (default: $MONITORING_NAMESPACE)
    -h, --help                    Show this help message
EOF
}

record_test() {
  local test_name="$1" status="$2" message="$3"
  TOTAL_TESTS=$((TOTAL_TESTS + 1))
  if [ "$status" = "PASS" ]; then
    PASSED_TESTS=$((PASSED_TESTS + 1))
    log_success "$test_name: $message"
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

generate_traffic() {
  log_info "Generating a request to $SERVICE_NAME so it emits a fresh trace..."
  # Through the API server's service proxy, so it works for any language and port (the old exec ran python3 on :8000).
  # Every golden-path Service names its port "http". A non-2xx answer still reaches the app and still emits a trace.
  kubectl get --raw "/api/v1/namespaces/$NAMESPACE/services/${SERVICE_NAME}:http/proxy/health" &> /dev/null \
    || log_warning "No 2xx from $SERVICE_NAME through the service proxy while generating traffic (continuing - may already have recent traces)"
  sleep 5
}

check_tempo_traces() {
  log_info "Checking Tempo for recent $SERVICE_NAME traces..."
  # NOTE: tempo's Service only exposes port 3100 (the chart's default
  # query-API port), but this deployment overrides config.server.http_listen_port
  # to 3200 without also exposing it on the Service - port-forward straight to
  # the pod on 3200 instead (see tempo-application.yaml's `config:` override).
  kubectl port-forward -n "$MONITORING_NAMESPACE" pod/tempo-0 3200:3200 &> /tmp/tempo-pf.log &
  PF_PID=$!
  wait_for_http "http://localhost:3200/ready" 20 > /dev/null || true

  local resp
  resp=$(curl -s --connect-timeout 5 "http://localhost:3200/api/search?tags=service.name%3D${SERVICE_NAME}&limit=5" 2> /dev/null || echo "")
  kill "$PF_PID" &> /dev/null || true
  PF_PID=""

  if [ -z "$resp" ]; then
    record_test "Tempo Reachable" "FAIL" "Could not reach Tempo query API via port-forward: $(tail -n 3 /tmp/tempo-pf.log 2> /dev/null | tr '\n' ' ')"
    return 1
  fi
  record_test "Tempo Reachable" "PASS" "Tempo query API responded"

  local trace_count
  trace_count=$(echo "$resp" | jq -r '.traces | length' 2> /dev/null || echo 0)
  if [ "${trace_count:-0}" -gt 0 ] 2> /dev/null; then
    record_test "Tempo Traces" "PASS" "Found $trace_count recent trace(s) for service '$SERVICE_NAME'"
  else
    record_test "Tempo Traces" "FAIL" "No recent traces found in Tempo for service '$SERVICE_NAME'"
  fi
}

check_prometheus_metrics() {
  log_info "Checking Prometheus for recent $SERVICE_NAME metrics..."
  kubectl port-forward -n "$MONITORING_NAMESPACE" svc/prometheus-prometheus 9090:9090 &> /tmp/prom-pf.log &
  PF_PID=$!
  wait_for_http "http://localhost:9090/-/ready" 20 > /dev/null || true

  local resp
  resp=$(curl -s --connect-timeout 5 "http://localhost:9090/api/v1/query?query=up%7Bjob%3D~%22.*${SERVICE_NAME}.*%22%7D" 2> /dev/null || echo "")
  kill "$PF_PID" &> /dev/null || true
  PF_PID=""

  if [ -z "$resp" ]; then
    record_test "Prometheus Reachable" "FAIL" "Could not reach Prometheus query API via port-forward"
    return 1
  fi
  record_test "Prometheus Reachable" "PASS" "Prometheus query API responded"

  local result_count
  result_count=$(echo "$resp" | jq -r '.data.result | length' 2> /dev/null || echo 0)
  if [ "${result_count:-0}" -gt 0 ] 2> /dev/null; then
    record_test "Prometheus Metrics" "PASS" "Found $result_count metric series matching '$SERVICE_NAME'"
  else
    record_test "Prometheus Metrics" "FAIL" "No metric series found matching '$SERVICE_NAME' - check ServiceMonitor/scrape config"
  fi
}

check_otel_collector_health() {
  log_info "Checking OpenTelemetry Collector health..."
  local pods_json ready_count total_count
  pods_json=$(kubectl get pods -n "$MONITORING_NAMESPACE" -l "$OTEL_LABEL_SELECTOR" -o json 2> /dev/null || echo '{"items":[]}')
  total_count=$(echo "$pods_json" | jq '.items | length')

  if [ "$total_count" -eq 0 ]; then
    record_test "OTel Collector Pods" "FAIL" "No OpenTelemetry Collector pods found in namespace '$MONITORING_NAMESPACE'"
    return 1
  fi

  ready_count=$(echo "$pods_json" | jq '[.items[] | select(.status.conditions[]? | select(.type=="Ready" and .status=="True"))] | length')
  if [ "$ready_count" -eq "$total_count" ]; then
    record_test "OTel Collector Pods" "PASS" "$ready_count/$total_count collector pod(s) Ready"
  else
    record_test "OTel Collector Pods" "FAIL" "$ready_count/$total_count collector pod(s) Ready"
    return 1
  fi

  local pod_name
  pod_name=$(echo "$pods_json" | jq -r '.items[0].metadata.name')
  kubectl port-forward -n "$MONITORING_NAMESPACE" "pod/$pod_name" 13133:13133 &> /tmp/otel-health-pf.log &
  PF_PID=$!
  wait_for_http "http://localhost:13133" 20 > /dev/null || true

  local health_resp
  health_resp=$(curl -s --connect-timeout 5 "http://localhost:13133" 2> /dev/null || echo "")
  kill "$PF_PID" &> /dev/null || true
  PF_PID=""

  if echo "$health_resp" | grep -qi "Server available"; then
    record_test "OTel Collector Health Endpoint" "PASS" "health_check extension reports available"
  else
    record_test "OTel Collector Health Endpoint" "FAIL" "health_check extension on port 13133 did not report available"
  fi
}

check_loki_health() {
  log_info "Checking Loki readiness..."
  kubectl port-forward -n "$LOGGING_NAMESPACE" "svc/$LOKI_SERVICE" 3100:3100 &> /tmp/loki-pf.log &
  PF_PID=$!

  local http_status
  http_status=$(wait_for_http "http://localhost:3100/ready" 20 || true)
  kill "$PF_PID" &> /dev/null || true
  PF_PID=""

  if [ -z "$http_status" ]; then
    record_test "Loki Reachable" "FAIL" "Could not reach Loki /ready endpoint via port-forward"
    return 1
  fi
  record_test "Loki Reachable" "PASS" "Loki /ready endpoint responded"

  if [ "$http_status" = "200" ]; then
    record_test "Loki Ready" "PASS" "Loki reports ready (HTTP 200)"
  else
    record_test "Loki Ready" "FAIL" "Loki /ready returned HTTP $http_status (expected 200)"
  fi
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
    --arg plane "observability" \
    --arg test_name "Golden Path - Observability Plane" \
    --arg timestamp "$timestamp" \
    --arg service "$SERVICE_NAME" \
    --argjson total "$TOTAL_TESTS" --argjson passed "$PASSED_TESTS" --argjson failed "$FAILED_TESTS" \
    --arg pass_rate "${pass_rate}%" --argjson results "$results_json" \
    '{plane:$plane,test_name:$test_name,timestamp:$timestamp,service:$service,summary:{total:$total,passed:$passed,failed:$failed,pass_rate:$pass_rate},results:$results}' \
    > "$REPORT_FILE"
  log_info "Report saved to: $REPORT_FILE"
}

print_summary() {
  echo ""
  echo "=========================================="
  echo "Golden Path - Observability Plane Summary"
  echo "=========================================="
  echo "Total: $TOTAL_TESTS  Passed: $PASSED_TESTS  Failed: $FAILED_TESTS"
  if [ $FAILED_TESTS -eq 0 ]; then
    log_success "Observability plane verified ✅"
    return 0
  else
    log_error "Observability plane has failures ❌"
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
      -m | --monitoring-ns)
        MONITORING_NAMESPACE="$2"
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

  log_info "Starting golden path observability-plane validation..."
  generate_traffic
  check_tempo_traces || {
    generate_report
    print_summary
    exit 1
  }
  check_prometheus_metrics || {
    generate_report
    print_summary
    exit 1
  }
  check_otel_collector_health || {
    generate_report
    print_summary
    exit 1
  }
  check_loki_health || {
    generate_report
    print_summary
    exit 1
  }
  generate_report
  print_summary
}

# Run only when executed, so tests can source the checks.
if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
  main "$@"
fi
