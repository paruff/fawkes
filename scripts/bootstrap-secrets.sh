#!/usr/bin/env bash
# Create what must exist before Argo CD starts: OpenBao's unseal key, random, so it
# never lives in Git. Everything else is stored in OpenBao by store-secrets.sh.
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

# OpenBao's static seal key (ADR-037): 32 random bytes, created once and never replaced,
# or OpenBao's storage can no longer be decrypted.
unseal_key="$(mktemp)"
trap 'rm -f "$unseal_key"' EXIT
openssl rand -out "$unseal_key" 32
[[ "$(wc -c < "$unseal_key")" -eq 32 ]] || {
  echo "openssl did not produce a 32-byte key" >&2
  exit 1
}
ensure_secret openbao openbao-unseal-key --from-file=key="$unseal_key"
