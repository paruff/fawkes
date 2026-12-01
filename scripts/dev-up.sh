#!/usr/bin/env bash
# =============================================================================
# dev-up.sh — bring up a fully functional Fawkes local environment
#
# Starts a k3d cluster and installs exactly 5 components:
#   1. ArgoCD         (GitOps controller)
#   2. kube-prometheus-stack (Prometheus + Grafana)
#   3. OpenBao + External Secrets (secrets, from platform/apps via ArgoCD)
#   4. Backstage      (developer portal)
#   5. podinfo sample app deployed via ArgoCD
#
# Prerequisites: docker, k3d, kubectl, helm, jq, openssl
# Usage: ./scripts/dev-up.sh  (or: make dev-up)
# =============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

CLUSTER_NAME="${FAWKES_CLUSTER:-fawkes-dev}"
ARGOCD_NS="argocd"
BACKSTAGE_NS="backstage"
MONITORING_NS="monitoring"
SAMPLE_NS="sample-apps"

# Helm chart versions (pinned)
ARGOCD_CHART_VERSION="10.20.0"
BACKSTAGE_CHART_VERSION="2.11.0"
PROMETHEUS_CHART_VERSION="93.11.1"
# Dev-only Grafana admin password; override with GRAFANA_ADMIN_PASSWORD. Never reuse in production.
GRAFANA_ADMIN_PASSWORD="${GRAFANA_ADMIN_PASSWORD:-fawkes-grafana}" # pragma: allowlist secret

log() { echo "$(date -u +%H:%M:%S) $*"; }
step() {
  echo
  log "──────────────────────────────────────────"
  log "▶  $*"
  log "──────────────────────────────────────────"
}
ok() { log "✅  $*"; }
warn() { log "⚠️   $*"; }

# ---------------------------------------------------------------------------
# 1. Dependency check
# ---------------------------------------------------------------------------
step "Checking prerequisites"
MISSING=()
for cmd in docker k3d kubectl helm jq openssl; do
  if ! command -v "$cmd" &> /dev/null; then
    MISSING+=("$cmd")
  fi
done

if [[ "${#MISSING[@]}" -gt 0 ]]; then
  echo "❌  Missing required tools: ${MISSING[*]}"
  echo ""
  echo "Install hints:"
  echo "  docker   → https://docs.docker.com/get-docker/"
  echo "  k3d      → brew install k3d  OR  https://k3d.io"
  echo "  kubectl  → brew install kubectl"
  echo "  helm     → brew install helm"
  exit 1
fi
ok "All prerequisites found"
# Check if Docker daemon is running
if ! docker info &> /dev/null; then
  echo "❌ Docker is installed but not running."
  echo "Start Docker Desktop and retry."
  exit 1
fi

# ---------------------------------------------------------------------------
# 2. Create k3d cluster (skip if already running)
# ---------------------------------------------------------------------------
step "Creating k3d cluster: ${CLUSTER_NAME}"
if k3d cluster list 2> /dev/null | grep -q "^${CLUSTER_NAME} "; then
  warn "Cluster '${CLUSTER_NAME}' already exists — skipping creation"
else
  k3d cluster create "${CLUSTER_NAME}" \
    --image rancher/k3s:v1.37.2-k3s1 \
    --port "8080:80@loadbalancer" \
    --port "8443:443@loadbalancer" \
    --agents 2 \
    --wait
  ok "Cluster '${CLUSTER_NAME}' created"
fi

# Merge and switch kubeconfig context
k3d kubeconfig merge "${CLUSTER_NAME}" --kubeconfig-merge-default --kubeconfig-switch-context
ok "kubectl context switched to k3d-${CLUSTER_NAME}"

# ---------------------------------------------------------------------------
# 3. Add Helm repositories
# ---------------------------------------------------------------------------
step "Adding Helm repositories"
helm repo add argo https://argoproj.github.io/argo-helm 2> /dev/null || true
helm repo add backstage https://backstage.github.io/charts 2> /dev/null || true
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts 2> /dev/null || true
helm repo add podinfo https://stefanprodan.github.io/podinfo 2> /dev/null || true
helm repo update
ok "Helm repo updated (ArgoCD only)"

# ---------------------------------------------------------------------------
# 4. ArgoCD
# ---------------------------------------------------------------------------
step "Installing ArgoCD"
kubectl create namespace "${ARGOCD_NS}" --dry-run=client -o yaml | kubectl apply -f -
helm upgrade --install argocd argo/argo-cd \
  --version "${ARGOCD_CHART_VERSION}" \
  --namespace "${ARGOCD_NS}" \
  --set server.service.type=ClusterIP \
  --set configs.params."server\.insecure"=true \
  --set configs.params."applicationsetcontroller\.enable\.policy\.override"=true \
  --wait --timeout 5m
ok "ArgoCD installed (namespace: ${ARGOCD_NS})"

log "All other apps (Prometheus, Backstage, podinfo) will be deployed by ArgoCD via GitOps."

# ---------------------------------------------------------------------------
# 6. kube-prometheus-stack (Prometheus + Grafana)
# ---------------------------------------------------------------------------
step "Installing Prometheus + Grafana (kube-prometheus-stack)"
kubectl create namespace "${MONITORING_NS}" --dry-run=client -o yaml | kubectl apply -f -
# Helm never upgrades CRDs, so an existing cluster needs them applied first.
helm show crds prometheus-community/kube-prometheus-stack --version "${PROMETHEUS_CHART_VERSION}" \
  | kubectl apply --server-side --force-conflicts -f -
# WARNING: dev-only password — never use this password in production
helm upgrade --install kube-prometheus-stack prometheus-community/kube-prometheus-stack \
  --version "${PROMETHEUS_CHART_VERSION}" \
  --namespace "${MONITORING_NS}" \
  --set grafana.adminPassword="${GRAFANA_ADMIN_PASSWORD}" \
  --set grafana.service.type=ClusterIP \
  --set prometheus.service.type=ClusterIP \
  --set alertmanager.enabled=false \
  --set kubeStateMetrics.enabled=true \
  --set nodeExporter.enabled=true \
  --wait --timeout 8m
ok "Prometheus + Grafana installed (namespace: ${MONITORING_NS})"

# ---------------------------------------------------------------------------
# OpenBao and External Secrets, the same Applications every cluster uses
# (ADR-037). Argo CD syncs them from main, so versions live in one place.
# ---------------------------------------------------------------------------
step "Installing OpenBao and External Secrets"
"${SCRIPT_DIR}/bootstrap-secrets.sh" # the unseal key must exist before OpenBao starts
for app in openbao/openbao-application external-secrets/external-secrets-operator-application openbao-secrets/openbao-secrets-application; do
  kubectl apply -f "${SCRIPT_DIR}/../platform/apps/${app}.yaml"
done
"${SCRIPT_DIR}/store-secrets.sh" # waits for OpenBao, then stores the generated secrets
ok "OpenBao installed (namespace: openbao)"

# ---------------------------------------------------------------------------
# 7. Backstage
# ---------------------------------------------------------------------------
step "Installing Backstage"
kubectl create namespace "${BACKSTAGE_NS}" --dry-run=client -o yaml | kubectl apply -f -
helm upgrade --install backstage backstage/backstage \
  --version "${BACKSTAGE_CHART_VERSION}" \
  --namespace "${BACKSTAGE_NS}" \
  --set backstage.image.tag=1.55.2 \
  --set backstage.appConfig.app.title="Fawkes IDP (Local)" \
  --set backstage.appConfig.app.baseUrl="http://localhost:7007" \
  --set backstage.appConfig.backend.baseUrl="http://localhost:7007" \
  --set backstage.appConfig.backend.cors.origin="http://localhost:7007" \
  --wait --timeout 8m
ok "Backstage installed (namespace: ${BACKSTAGE_NS})"

# ---------------------------------------------------------------------------
# 8. Sample app via ArgoCD (podinfo)
# ---------------------------------------------------------------------------
step "Deploying sample app (podinfo) via ArgoCD"
kubectl create namespace "${SAMPLE_NS}" --dry-run=client -o yaml | kubectl apply -f -

# Create an ArgoCD Application manifest for podinfo
kubectl apply -f - << 'EOF'
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: podinfo
  namespace: argocd
  labels:
    app: podinfo
    managed-by: fawkes
spec:
  project: default
  source:
    repoURL: https://stefanprodan.github.io/podinfo
    chart: podinfo
    targetRevision: 6.7.0
    helm:
      values: |
        replicaCount: 1
        resources:
          requests:
            cpu: "50m"
            memory: "64Mi"
          limits:
            cpu: "200m"
            memory: "128Mi"
  destination:
    server: https://kubernetes.default.svc
    namespace: sample-apps
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
    syncOptions:
      - CreateNamespace=true
EOF

ok "podinfo ArgoCD Application created"

# Wait for podinfo deployment to become available (ArgoCD syncs it asynchronously)
log "Waiting for podinfo to be deployed by ArgoCD (up to 2 min)..."
kubectl wait --for=condition=available deployment/podinfo \
  --namespace "${SAMPLE_NS}" --timeout=120s 2> /dev/null \
  || log "⚠️  podinfo not yet available — ArgoCD may still be syncing (check: make dev-status)"

ok "podinfo ArgoCD Application created"
# ---------------------------------------------------------------------------
# 9. Print status
# ---------------------------------------------------------------------------
echo
"${SCRIPT_DIR}/dev-status.sh"
