#!/usr/bin/env bash
# =============================================================================
# File: scripts/session.sh
# Purpose: Start and end a work session on the Azure dev cluster and the NUC.
# Usage: ./scripts/session.sh start | stop | verify
#   start   starts the stopped AKS cluster; runs ignite.sh only if there is none;
#           then verifies
#   stop    verifies FIRST (a stopped cluster cannot be checked), then stops the AKS
#           cluster (data is kept) and powers off the NUC. A failed verification
#           never blocks the shutdown, but the exit code reports it.
#   verify  repo checks, then every cluster, then the golden-path planes on AKS
# Verification follows docs/ai-sdlc/client-scale-delivery/plan.md: the same plane
# scripts everywhere, local before commit, cloud before merge.
# Set SESSION_VERIFY=0 to skip it. Overrides: FAWKES_REPO_UNIT, FAWKES_REPO_RENDER,
# FAWKES_LAN_CONTEXTS (kube contexts, default "nuc k3s-lan"), FAWKES_PLANES_DIR.
# =============================================================================
set -euo pipefail

RG="${FAWKES_AZ_RESOURCE_GROUP:-fawkes-dev-rg}"
CLUSTER="${FAWKES_AKS_CLUSTER:-fawkes-dev-aks}"
NUC="${FAWKES_NUC_HOST:-nuc}" # an ssh host; needs passwordless sudo for shutdown
IGNITE="${IGNITE:-$(dirname "${BASH_SOURCE[0]}")/ignite.sh}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VERIFY="${SESSION_VERIFY:-1}"
REPO_UNIT="${FAWKES_REPO_UNIT:-pytest tests/unit -q}"
REPO_RENDER="${FAWKES_REPO_RENDER:-scripts/render-all-applications.sh}"
LAN_CONTEXTS="${FAWKES_LAN_CONTEXTS:-nuc k3s-lan}"
PLANES_DIR="${FAWKES_PLANES_DIR:-$ROOT/scripts}"
passed=0 failed=0 skipped=0

log() { echo "$(date -u +%H:%M:%S) $*"; }

# result PASS|FAIL|SKIP <name> [detail]
result() {
  case "$1" in
    PASS) passed=$((passed + 1)) ;;
    FAIL) failed=$((failed + 1)) ;;
    *) skipped=$((skipped + 1)) ;;
  esac
  log "  $1  $2${3:+ - $3}"
}

verify_repo() {
  local name cmd
  for name in unit render; do
    [[ $name == unit ]] && cmd="$REPO_UNIT" || cmd="$REPO_RENDER"
    if (cd "$ROOT" && bash -c "$cmd") > /dev/null 2>&1; then
      result PASS "repo: $name"
    else
      result FAIL "repo: $name" "$cmd"
    fi
  done
}

# Reachable, every node Ready, and every Argo CD Application Synced and Healthy.
verify_cluster() {
  local ctx="$1" nodes bad
  if ! nodes="$(kubectl --context "$ctx" get nodes --no-headers 2> /dev/null)" || [[ -z "$nodes" ]]; then
    result FAIL "env $ctx" "unreachable"
    return 0
  fi
  bad="$(grep -vc ' Ready' <<< "$nodes" || true)"
  if [[ "$bad" -gt 0 ]]; then
    result FAIL "env $ctx nodes" "$bad not Ready"
  else
    result PASS "env $ctx nodes"
  fi
  if ! kubectl --context "$ctx" get namespace argocd > /dev/null 2>&1; then
    result SKIP "env $ctx argocd" "not installed"
    return 0
  fi
  bad="$(kubectl --context "$ctx" -n argocd get applications --no-headers 2> /dev/null | grep -vc 'Synced *Healthy' || true)"
  if [[ "$bad" -gt 0 ]]; then
    result FAIL "env $ctx applications" "$bad not Synced and Healthy"
  else
    result PASS "env $ctx applications"
  fi
}

# The golden path is deployed on AKS, so the plane scripts run there only.
verify_planes() {
  local prev script
  prev="$(kubectl config current-context 2> /dev/null || true)"
  if ! kubectl config use-context "$CLUSTER" > /dev/null 2>&1; then
    result FAIL "planes" "no kube context $CLUSTER"
    return 0
  fi
  for script in "$PLANES_DIR"/validate-golden-path-*.sh; do
    [[ -e "$script" ]] || continue
    if bash "$script" > /dev/null 2>&1; then
      result PASS "plane $(basename "$script" .sh)"
    else
      result FAIL "plane $(basename "$script" .sh)" "see reports/"
    fi
  done
  [[ -z "$prev" ]] || kubectl config use-context "$prev" > /dev/null 2>&1 || true
}

# Returns 1 when anything failed. SKIP never fails.
run_verification() {
  if [[ "$VERIFY" != 1 ]]; then
    log "Verification skipped (SESSION_VERIFY=0)"
    return 0
  fi
  local ctx state
  passed=0 failed=0 skipped=0
  log "Verifying repo, Azure and LAN"
  verify_repo
  state="$(power_state)" || state=""
  if [[ "$state" == Running ]]; then
    verify_cluster "$CLUSTER"
    verify_planes
  else
    result SKIP "env $CLUSTER" "${state:-not readable}, not running"
  fi
  for ctx in $LAN_CONTEXTS; do verify_cluster "$ctx"; done
  log "Verification: ${passed} passed, ${failed} failed, ${skipped} skipped"
  [[ $failed -eq 0 ]]
}

# Prints the cluster's power state, or nothing when there is no such cluster.
# `az aks list` fails only on real errors, so an expired login never looks like "no cluster".
power_state() {
  az aks list --query "[?name=='${CLUSTER}' && resourceGroup=='${RG}'].powerState.code" -o tsv
}

nuc_ssh() { ssh -o BatchMode=yes -o ConnectTimeout=8 "$NUC" "$@"; }

start_session() {
  local state
  state="$(power_state)" || {
    log "❌  Could not read Azure (try: az login). Nothing was changed."
    return 1
  }
  case "$state" in
    "")
      log "No cluster ${CLUSTER}: running ignite.sh"
      "$IGNITE" --provider azure dev
      ;;
    Stopped)
      log "Starting ${CLUSTER} (takes several minutes)"
      az aks start --resource-group "$RG" --name "$CLUSTER"
      ;;
    *) log "${CLUSTER} is already ${state}" ;;
  esac
  az aks get-credentials --resource-group "$RG" --name "$CLUSTER" --overwrite-existing

  # The NUC is on Wi-Fi only, so it cannot be woken over the network.
  if nuc_ssh true; then
    log "✅  ${NUC} is up"
  else
    log "⚠️   ${NUC} is not reachable: press its power button if you need it"
  fi

  run_verification
}

stop_azure() {
  local state
  state="$(power_state)" || {
    log "❌  Could not read Azure (try: az login). The cluster may still be running and billing."
    return 1
  }
  if [[ "$state" != "Running" ]]; then
    log "${CLUSTER}: ${state:-no such cluster}, nothing to stop"
    return 0
  fi
  log "Stopping ${CLUSTER}"
  az aks stop --resource-group "$RG" --name "$CLUSTER" || {
    log "❌  Stop failed: ${CLUSTER} may still be running and billing."
    return 1
  }
}

stop_nuc() {
  if ! nuc_ssh true; then
    log "⚠️   ${NUC} is not reachable: it may already be off. Check it."
    return 1
  fi
  log "Powering off ${NUC}"
  nuc_ssh 'sudo -n shutdown -h now' || {
    log "❌  Could not power off ${NUC}"
    return 1
  }
}

case "${1:-}" in
  start) start_session ;;
  verify) run_verification ;;
  stop)
    problems=0
    # Verify first: once the cluster is stopped and the NUC is off there is nothing to check.
    run_verification || problems=1
    stop_azure || problems=1
    stop_nuc || problems=1
    [[ $problems -eq 0 ]] && log "✅  Session closed"
    exit "$problems"
    ;;
  *)
    echo "Usage: $0 start | stop | verify" >&2
    exit 2
    ;;
esac
