#!/usr/bin/env bash
# scripts/on-cluster.sh — run one command against exactly one cluster, or not at all.
# It copies that cluster's context into a private kubeconfig and points KUBECONFIG at the copy, so the
# command cannot fall back to whatever context is current (an empty KUBECONFIG once sent a write meant
# for k3s-lan to AKS). Nothing runs unless the copy exists, is not empty and names the cluster asked for.
#
# Usage: scripts/on-cluster.sh <aks|lan> [--namespace <ns>] -- <command> [args...]
#   AKS_CONTEXT (fawkes-dev-aks), LAN_CONTEXT (k3s-lan) name the kubeconfig contexts.
#   --namespace sets the copy's default namespace; `argocd --core` reads it (use: --namespace argocd).
#   The command sees KUBECONFIG and ON_CLUSTER (aks|lan). Its exit code is passed through.
# Example: scripts/on-cluster.sh lan --namespace argocd -- argocd --core app list
# Exit: 64 usage error, 1 the cluster could not be pinned, otherwise the command's own exit code.
set -euo pipefail

usage() {
  sed -n 's/^# \{0,1\}//p' "$0" | sed -n '/^Usage/,/^Exit/p' >&2
  exit 64
}
die() {
  echo "on-cluster: $*" >&2
  exit 1
}

name="${1:-}"
[[ $# -gt 0 ]] && shift
case "$name" in
  aks) ctx="${AKS_CONTEXT:-fawkes-dev-aks}" ;;
  lan) ctx="${LAN_CONTEXT:-k3s-lan}" ;;
  *) usage ;;
esac
ns=""
if [[ "${1:-}" == --namespace ]]; then
  ns="${2:-}"
  [[ -n "$ns" ]] || usage
  shift 2
fi
[[ "${1:-}" == -- ]] || usage
shift
[[ $# -gt 0 ]] || usage

kubectl config get-contexts -o name | grep -Fxq -- "$ctx" || die "context $ctx is not in your kubeconfig; nothing was run"

umask 077
kc="$(mktemp "${TMPDIR:-/tmp}/on-cluster.XXXXXX")"
trap 'rm -f "$kc"' EXIT
kubectl config view --minify --flatten --context "$ctx" > "$kc" || die "could not extract context $ctx; nothing was run"
[[ -s "$kc" ]] || die "the kubeconfig extract for $ctx is empty; nothing was run"
[[ "$(KUBECONFIG="$kc" kubectl config current-context)" == "$ctx" ]] || die "the extract does not name $ctx; nothing was run"
[[ -z "$ns" ]] || KUBECONFIG="$kc" kubectl config set-context --current --namespace="$ns" > /dev/null

echo "on-cluster: $name ($ctx)" >&2
set +e
KUBECONFIG="$kc" ON_CLUSTER="$name" "$@"
exit $?
