#!/usr/bin/env bash
# scripts/check-lan-cluster.sh — is k3s-lan healthy, degraded or unreachable? (#2955)
# Read-only. Prints no API address and no kubeconfig. Exit: 0 healthy, 1 degraded, 2 unreachable.
# A node tainted fawkes.io/intermittent may be off; a node without it may not.
set -euo pipefail

CTX="${LAN_CONTEXT:-k3s-lan}"
TIMEOUT="${LAN_CHECK_TIMEOUT:-10}"
TAINT="fawkes.io/intermittent"

fails=0
warn() { echo "warn  $*"; }
fail() {
  echo "fail  $*"
  fails=$((fails + 1))
}
k() { kubectl --context "$CTX" --request-timeout="${TIMEOUT}s" "$@"; }

if ! k get --raw /readyz > /dev/null 2>&1; then
  echo "unreachable  $CTX: the API did not answer within ${TIMEOUT}s"
  echo "$CTX: unreachable"
  exit 2
fi

nodes=$(k get nodes --no-headers 2> /dev/null) || nodes=""
while read -r name state _; do
  [[ -n "$name" ]] || continue
  [[ "$state" == *NotReady* ]] || continue
  if k get node "$name" -o jsonpath='{.spec.taints[*].key}' 2> /dev/null | grep -qxF "$TAINT"; then
    warn "node $name is NotReady and tainted $TAINT: expected while it sleeps"
  else
    fail "node $name is NotReady: start it, or taint it $TAINT (scripts/homelab/join-colima-worker.sh INTERMITTENT=true)"
  fi
done <<< "$nodes"

apps=$(k -n argocd get applications -o jsonpath='{range .items[*]}{.metadata.name}{" "}{.status.health.status}{"\n"}{end}' 2> /dev/null) || apps=""
while read -r app health _; do
  [[ "$health" == Degraded ]] || continue
  fail "Argo CD application $app is Degraded: kubectl --context $CTX -n argocd describe application $app"
done <<< "$apps"

if ((fails > 0)); then
  echo "$CTX: degraded ($fails problem(s))"
  exit 1
fi
echo "$CTX: healthy"
