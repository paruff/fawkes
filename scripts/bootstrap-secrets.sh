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

# Database logins for the shared CloudNativePG cluster (platform/apps/postgresql).
# ensure_db_secret <secret name> <user> <database> [uri scheme]
ensure_db_secret() {
  local password host=db-shared-dev-rw.fawkes.svc.cluster.local
  password="$(openssl rand -hex 24)"
  ensure_secret fawkes "$1" --type=kubernetes.io/basic-auth \
    --from-literal=username="$2" \
    --from-literal=password="$password" \
    --from-literal=database="$3" \
    --from-literal=dbname="$3" \
    --from-literal=host="$host" \
    --from-literal=port=5432 \
    --from-literal=uri="${4:-postgresql}://$2:$password@$host:5432/$3" \
    --from-literal=pgpass="$host:5432:$3:$2:$password"
}

ensure_db_secret db-shared-dev-credentials app app
ensure_db_secret db-backstage-credentials backstage_user backstage_db
ensure_db_secret db-datahub-credentials datahub_user datahub
ensure_db_secret db-discovery-credentials discovery_user discovery_metrics
ensure_db_secret db-experiment-credentials experiment_user experiment
ensure_db_secret db-focalboard-credentials focalboard_user focalboard
ensure_db_secret db-harbor-credentials harbor_user harbor
ensure_db_secret db-plausible-credentials plausible_user plausible_db
ensure_db_secret db-sonarqube-credentials sonarqube_user sonarqube
ensure_db_secret db-space-metrics-credentials space_metrics_user space_metrics postgresql+asyncpg
ensure_db_secret db-unleash-credentials unleash_user unleash
ensure_db_secret db-vsm-credentials vsm_user vsm_db
ensure_db_secret penpot-db-credentials penpot penpot

# HMAC key for the GitHub webhook; paste the same value into the webhook's "Secret" field.
ensure_secret fawkes github-webhook-secret \
  --from-literal=secretToken="$(openssl rand -hex 20)"
