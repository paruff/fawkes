#!/usr/bin/env bash
# =============================================================================
# File: scripts/lib/cluster.sh

set -euo pipefail
# Purpose: Cluster provisioning orchestration
# =============================================================================

# Loopback, private (RFC 1918, Tailscale), .local and single-label hosts only.
is_local_server() {
  local host="${1#*://}"
  host="${host%%/*}"
  [[ "$host" != *@* ]] || return 1
  if [[ "$host" == \[* ]]; then host="${host%%]*}]"; else host="${host%%:*}"; fi
  case "$host" in
    localhost | "[::1]" | 0.0.0.0 | kubernetes.docker.internal | host.docker.internal | *.local) return 0 ;;
  esac
  # A single label starts with a letter: 134744072 and 0x08080808 are public addresses.
  [[ "$host" =~ ^[A-Za-z][A-Za-z0-9_-]*$ ]] \
    || [[ "$host" =~ ^(127|10)(\.[0-9]+){3}$ ]] \
    || [[ "$host" =~ ^(192\.168|172\.(1[6-9]|2[0-9]|3[01])|100\.(6[4-9]|[7-9][0-9]|1[01][0-9]|12[0-7]))(\.[0-9]+){2}$ ]]
}

# A tunnel gives a cloud cluster a local address, but its nodes still name the cloud.
has_cloud_nodes() {
  local ids
  ids=$(kubectl get nodes -o jsonpath='{.items[*].spec.providerID}') || return 0
  [[ "$ids" =~ (azure|aws|gce):// ]]
}

# Without provisioning, kubectl may point anywhere; it must match the named provider.
require_provider_cluster() {
  local context server
  context=$(kubectl config current-context) || error_exit "No current kubectl context"
  server=$(kubectl config view --minify -o jsonpath='{.clusters[0].cluster.server}')
  case "${PROVIDER:-}" in
    azure) [[ "$server" =~ \.azmk8s\.io(:[0-9]+)?$ ]] ;;
    aws) [[ "$server" =~ \.eks\.amazonaws\.com(:[0-9]+)?$ ]] ;;
    gcp) [[ "$context" == gke_* ]] ;;
    # A private GKE endpoint has a private address, so check the context name too.
    local) [[ "$context" != gke_* ]] && is_local_server "$server" && ! has_cloud_nodes ;;
    *) return 0 ;;
  esac || error_exit "--provider ${PROVIDER} was given, but context '$context' ($server) is not a ${PROVIDER} cluster. Switch context first."
}

provision_cluster() {
  if [[ -n "${PROVIDER}" ]]; then
    case "${PROVIDER}" in
      local)
        provision_local_cluster
        ;;
      aws)
        provision_aws_cluster
        ;;
      azure)
        provision_azure_cluster
        ;;
      gcp)
        provision_gcp_cluster
        ;;
      *)
        error_exit "Unhandled provider '${PROVIDER}'"
        ;;
    esac
    echo "✅ Kubernetes context set and reachable."
    return 0
  fi

  echo "🔍 Checking available Kubernetes contexts..."
  kubectl config get-contexts || true
  local ACTIVE_CONTEXT
  ACTIVE_CONTEXT=$(kubectl config current-context 2> /dev/null || echo "")
  if [[ -n "$ACTIVE_CONTEXT" ]]; then
    echo "Current active context: $ACTIVE_CONTEXT"
    if kubectl cluster-info &> /dev/null; then
      read -p "Do you want to use the current context '$ACTIVE_CONTEXT'? [y/N]: " USE_CURRENT
      if [[ ! "$USE_CURRENT" =~ ^[Yy]$ ]]; then
        error_exit "Aborted by user."
      fi
      echo "✅ Using current context: $ACTIVE_CONTEXT"
    else
      echo "Current context '$ACTIVE_CONTEXT' is not reachable."
      if [[ "${ENV}" == "local" ]]; then
        provision_local_cluster
      else
        error_exit "Current context not reachable. Aborting."
      fi
    fi
  else
    if [[ "${ENV}" == "local" ]]; then
      provision_local_cluster
    else
      error_exit "No active Kubernetes context found. Configure kubectl and try again."
    fi
  fi
  echo "✅ Kubernetes context set and reachable."
}
