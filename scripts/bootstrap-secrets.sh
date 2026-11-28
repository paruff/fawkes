#!/usr/bin/env bash
# Create the credentials a new cluster needs, with random values, so none live in Git.
# Safe to re-run: an existing Secret is never changed. Uses the current kubectl context.
set -euo pipefail

ensure_namespace() {
  kubectl get namespace "$1" > /dev/null 2>&1 || kubectl create namespace "$1"
}

# ensure_secret <namespace> <name> <kubectl create secret generic args...>
ensure_secret() {
  local namespace="$1" name="$2"
  shift 2
  ensure_namespace "$namespace"
  if kubectl -n "$namespace" get secret "$name" > /dev/null 2>&1; then
    echo "keep    $namespace/$name"
    return
  fi
  kubectl -n "$namespace" create secret generic "$name" "$@" > /dev/null
  echo "created $namespace/$name"
}

ensure_secret monitoring grafana-admin \
  --from-literal=admin-user=admin \
  --from-literal=admin-password="$(openssl rand -hex 24)"
