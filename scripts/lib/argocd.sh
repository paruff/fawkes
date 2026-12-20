#!/usr/bin/env bash
# =============================================================================
# File: scripts/lib/argocd.sh

set -euo pipefail
# Purpose: ArgoCD deployment and management
# =============================================================================

maybe_cleanup_argocd_cluster_resources() {
  if [[ "${ENV}" != "local" ]]; then return 0; fi
  if [[ ${DRY_RUN:-0} -eq 1 ]]; then
    echo "[DRY-RUN] Skipping Argo CD cluster resource cleanup"
    return 0
  fi
  set +e
  if kubectl get clusterrole argocd-application-controller > /dev/null 2>&1 \
    || kubectl get crd applications.argoproj.io > /dev/null 2>&1; then
    echo "⚠️  Detected pre-existing Argo CD cluster-scoped resources. These can block Helm from installing."
    local do_clean="N"
    if [[ "${AUTO_CLEAN_ARGO:-}" == "1" || "${AUTO_CLEAN_ARGO:-}" == "true" || "${2:-}" == "--auto-clean" ]]; then
      do_clean="Y"
    else
      read -r -p "Do you want to clean them up now? [y/N]: " do_clean
    fi
    if [[ "$do_clean" =~ ^[Yy]$ ]]; then
      echo "🧹 Removing Argo CD cluster-scoped resources (CRDs, ClusterRoles, ClusterRoleBindings)..."
      local CRDS
      CRDS=$(kubectl get crd -o name 2> /dev/null | grep -E 'argoproj.io' || true)
      if [[ -n "$CRDS" ]]; then echo "$CRDS" | xargs kubectl delete --wait --ignore-not-found; fi
      local CROLES
      CROLES=$(kubectl get clusterrole -o name 2> /dev/null | grep -E '^clusterrole/argocd' || true)
      if [[ -n "$CROLES" ]]; then echo "$CROLES" | xargs kubectl delete --wait --ignore-not-found; fi
      local CRBINDINGS
      CRBINDINGS=$(kubectl get clusterrolebinding -o name 2> /dev/null | grep -E '^clusterrolebinding/argocd' || true)
      if [[ -n "$CRBINDINGS" ]]; then echo "$CRBINDINGS" | xargs kubectl delete --wait --ignore-not-found; fi
      echo "✅ Cleanup complete."
    else
      echo "Proceeding without cleanup; Helm may fail if resources exist."
    fi
  fi
  set -e
}

# Resolve kubeconfig for ArgoCD deployment.
# Prefers the file set by try_set_kubeconfig_from_tf_outputs (via KUBECONFIG env var)
# over creating a new temp file from kubectl config view, which may capture the wrong context.
resolve_kubeconfig_for_argocd() {
  local kubeconfig_path="${KUBECONFIG:-}"
  if [[ -n "${kubeconfig_path}" ]]; then
    # Single file path (typical from try_set_kubeconfig_from_tf_outputs)
    if [[ -f "${kubeconfig_path}" ]]; then
      echo "${kubeconfig_path}"
      return 0
    fi
    # KUBECONFIG may contain multiple colon-separated paths; use the first valid one
    local IFS=':'
    local path
    for path in ${kubeconfig_path}; do
      if [[ -f "${path}" ]]; then
        echo "${path}"
        return 0
      fi
    done
  fi
  # Fallback: create a temp kubeconfig from current kubectl context
  # This is the old behavior, used only when KUBECONFIG is unset or invalid.
  if [[ -n "${KUBECONFIG:-}" ]]; then
    echo "[WARN] KUBECONFIG names no existing file; falling back to kubectl config view" >&2
  fi
  local fallback
  fallback=$(mktemp -t fawkes-kubeconfig-fallback-XXXX.yaml)
  kubectl config view --raw --minify --flatten > "${fallback}"
  echo "${fallback}"
}

# Validate and log the target cluster before deploying ArgoCD.
# Prevents silent deployment to the wrong cluster.
validate_cluster_target() {
  local kubeconfig_path="$1"
  local ctx
  ctx=$(KUBECONFIG="${kubeconfig_path}" kubectl config current-context 2> /dev/null || echo "unknown")
  local server
  server=$(KUBECONFIG="${kubeconfig_path}" kubectl config view --minify -o jsonpath='{.clusters[0].cluster.server}' 2> /dev/null || echo "unknown")
  echo "🎯 ArgoCD target cluster: context=${ctx}, server=${server}"
  if [[ "${ctx}" == "unknown" || "${server}" == "unknown" ]]; then
    error_exit "Cannot determine target cluster from kubeconfig at ${kubeconfig_path}. Aborting to prevent deploying ArgoCD to the wrong cluster."
  fi
}

# One Terraform workspace per target cluster, so one cluster's state is never applied to another.
# shortcut: two AKS clusters in one region would share a workspace; add the cluster name then.
# One Terraform workspace per cluster, so two clusters updated from the same machine never share
# Argo CD's state: AKS by region, any other cluster by its kube context (k3s-lan -> ctx-k3s-lan).
# Without a context it falls back to the old shared "default" workspace.
argocd_workspace_for_server() {
  local server="$1" context="${2:-}" safe
  if [[ "$server" =~ \.([a-z0-9]+)\.azmk8s\.io(:[0-9]+)?$ ]]; then
    echo "aks-${BASH_REMATCH[1]}"
  elif [[ -n "$context" ]]; then
    safe="$(tr '[:upper:]' '[:lower:]' <<< "$context" | sed -E 's/[^a-z0-9]+/-/g; s/^-+//; s/-+$//')"
    echo "ctx-${safe}"
  else
    echo "default"
  fi
}

# A cluster's own workspace starts empty, but Argo CD may already be installed there (by the old
# shared workspace, or by hand). Import that Helm release into the empty workspace, so the plan
# upgrades it in place instead of failing on a release name already in use. Changes only state.
argocd_adopt_existing_release() {
  local release="${ARGOCD_RELEASE_NAME:-argocd}" ns="${ARGO_NS:-argocd}" found
  if [[ -n "$(terraform state list 2> /dev/null)" ]]; then
    return 0
  fi
  found="$(kubectl -n "$ns" get secret -l "owner=helm,name=${release}" -o name 2>&1)" || {
    echo "Cannot check for an existing Argo CD release: ${found}" >&2
    return 1
  }
  [[ -n "$found" ]] || return 0
  echo "Argo CD release ${ns}/${release} is already on this cluster; importing it into this workspace"
  terraform import -input=false helm_release.argocd "${ns}/${release}" || {
    echo "Importing ${ns}/${release} into Terraform state failed. Nothing was applied." >&2
    return 1
  }
}

# Per-cluster Argo CD values, applied after the module's base values.yaml (variables.tf
# extra_values_files). One line per file. ARGOCD_EXTRA_VALUES (colon-separated) replaces the
# context's files. k3s-lan turns on the Dex test login (infra/terraform/argocd/values-lan.yaml).
argocd_extra_values_for_context() {
  local context="$1" module_dir
  module_dir="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")/../../infra/terraform/argocd" && pwd)"
  if [[ -n "${ARGOCD_EXTRA_VALUES:-}" ]]; then
    tr ':' '\n' <<< "${ARGOCD_EXTRA_VALUES}"
    return 0
  fi
  case "$context" in
    k3s-lan) echo "${module_dir}/values-lan.yaml" ;;
  esac
}

# The extra values files for a context as the Terraform list variable; stops if one is missing,
# so a typo cannot silently install the base values.
argocd_extra_values_tfvar() {
  local files f
  files="$(argocd_extra_values_for_context "$1")"
  while IFS= read -r f; do
    [[ -z "$f" || -f "$f" ]] || {
      echo "Argo CD values file not found: $f" >&2
      return 1
    }
  done <<< "$files"
  jq -cnR '[inputs | select(length > 0)]' <<< "$files"
}

deploy_argocd() {
  local TF_MODULE_DIR
  TF_MODULE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")/../../infra/terraform/argocd" && pwd)"
  echo "Deploying ArgoCD via Terraform module at ${TF_MODULE_DIR}"

  # Resolve kubeconfig: prefer the file set by try_set_kubeconfig_from_tf_outputs
  # over creating a new one from kubectl config view (which may capture the wrong context).
  local ARGOCD_KUBECONFIG
  ARGOCD_KUBECONFIG=$(resolve_kubeconfig_for_argocd)

  # Validate target cluster before deploying ArgoCD
  validate_cluster_target "${ARGOCD_KUBECONFIG}"

  local PREV_KUBECONFIG="${KUBECONFIG-}"
  local PREV_TF_VAR_KUBECONFIG_PATH="${TF_VAR_kubeconfig_path-}"
  export KUBECONFIG="${ARGOCD_KUBECONFIG}"
  export TF_VAR_kubeconfig_path="${ARGOCD_KUBECONFIG}"
  local extra_values
  extra_values="$(argocd_extra_values_tfvar "$(kubectl config current-context)")" \
    || error_exit "Argo CD values for this cluster are missing; nothing was applied"
  export TF_VAR_extra_values_files="${extra_values}"
  echo "Argo CD extra values files: ${extra_values}"
  echo "Using KUBECONFIG at ${KUBECONFIG} for Terraform operations"
  pushd "${TF_MODULE_DIR}" > /dev/null
  echo "Running: terraform init"
  terraform init -lockfile=readonly -input=false 2>&1 | tee terraform.log
  local server
  server=$(kubectl config view --minify -o jsonpath='{.clusters[0].cluster.server}')
  terraform workspace select -or-create "$(argocd_workspace_for_server "${server}" "$(kubectl config current-context)")"
  if [[ ${DRY_RUN:-0} -eq 0 ]]; then
    argocd_adopt_existing_release || error_exit "Could not adopt the Argo CD release already on this cluster"
  fi
  echo "Running: terraform plan"
  terraform plan -input=false -out=plan.tfplan 2>&1 | tee -a terraform.log
  local rc=0
  if [[ ${DRY_RUN:-0} -eq 1 ]]; then
    echo "[DRY-RUN] Skipping terraform apply for ArgoCD module"
  else
    echo "Applying plan.tfplan"
    terraform apply -input=false plan.tfplan 2>&1 | tee -a terraform.log
    rc=${PIPESTATUS[0]}
  fi
  popd > /dev/null
  if [[ -n "${PREV_KUBECONFIG-}" ]]; then
    export KUBECONFIG="${PREV_KUBECONFIG}"
  else
    unset KUBECONFIG
  fi
  if [[ -n "${PREV_TF_VAR_KUBECONFIG_PATH-}" ]]; then
    export TF_VAR_kubeconfig_path="${PREV_TF_VAR_KUBECONFIG_PATH}"
  else
    unset TF_VAR_kubeconfig_path
  fi
  unset TF_VAR_extra_values_files
  if [[ ${rc} -ne 0 ]]; then
    error_exit "Terraform apply for ArgoCD failed; see ${TF_MODULE_DIR}/terraform.log"
  fi
  if [[ ${DRY_RUN:-0} -eq 1 ]]; then
    echo "[DRY-RUN] Skipping ArgoCD wait and password steps"
    return 0
  fi
  echo "⏳ Waiting for ArgoCD server to be available..."
  kubectl wait --for=condition=available deployment/argocd-server -n "${ARGO_NS}" --timeout=300s
  ARGOCD_PASSWORD=$(kubectl -n "${ARGO_NS}" get secret argocd-initial-admin-secret -o jsonpath="{.data.password}" | base64 -d)
  if [[ "${ENV}" == "local" ]]; then
    local FAWKES_LOCAL_PASSWORD="${FAWKES_LOCAL_PASSWORD:-fawkesidp}"
    if command -v argocd > /dev/null 2>&1; then
      echo "🔐 Setting ArgoCD admin password to a local default for developers..."
      local svc_ports svc_scheme svc_target_port
      svc_ports=$(kubectl -n "${ARGO_NS}" get svc argocd-server -o jsonpath='{.spec.ports[*].port}' 2> /dev/null || echo "")
      if echo "${svc_ports}" | grep -qw 80; then
        svc_target_port=80
        svc_scheme="http"
        local argocd_login_flag="--plaintext"
      elif echo "${svc_ports}" | grep -qw 443; then
        svc_target_port=443
        svc_scheme="https"
        local argocd_login_flag="--insecure"
      else
        svc_target_port=$(kubectl -n "${ARGO_NS}" get svc argocd-server -o jsonpath='{.spec.ports[0].port}' 2> /dev/null || echo 80)
        svc_scheme="http"
        local argocd_login_flag="--plaintext"
      fi
      (
        kubectl -n "${ARGO_NS}" port-forward svc/argocd-server 8080:${svc_target_port} > /dev/null 2>&1 &
        echo $! > /tmp/fawkes-argocd-pf.pid
      )
      sleep 2
      set +e
      argocd login localhost:8080 --username admin --password "${ARGOCD_PASSWORD}" ${argocd_login_flag} > /dev/null 2>&1
      if [[ $? -eq 0 ]]; then
        argocd account update-password --current-password "${ARGOCD_PASSWORD}" --new-password "${FAWKES_LOCAL_PASSWORD}" > /dev/null 2>&1 && ARGOCD_PASSWORD="${FAWKES_LOCAL_PASSWORD}"
      else
        echo "[WARN] ArgoCD CLI login failed; attempting password change via kubectl proxy..." >&2
        (
          kubectl proxy --address 127.0.0.1 --port=8001 > /dev/null 2>&1 &
          echo $! > /tmp/fawkes-kubectl-proxy.pid
        )
        sleep 2
        local proxy_base="http://127.0.0.1:8001/api/v1/namespaces/${ARGO_NS}/services/${svc_scheme}:argocd-server:${svc_target_port}/proxy"
        local token
        token=$(curl -sk -X POST -H "Content-Type: application/json" \
          -d '{"username":"admin","password":"'"${ARGOCD_PASSWORD}"'"}' \
          "${proxy_base}/api/v1/session" | jq -r '.token // empty')
        if [[ -n "${token}" ]]; then
          # curl without -f/--fail exits 0 even on a 4xx/5xx response as long
          # as the connection succeeded - a real failure here (e.g. a
          # freshly-starting argocd-server not yet ready) was previously
          # silently treated as success, leaving ARGOCD_PASSWORD printed as
          # the new password when it had never actually been changed.
          local http_status
          http_status=$(curl -sk -o /dev/null -w '%{http_code}' -X PUT \
            -H "Authorization: Bearer ${token}" -H "Content-Type: application/json" \
            -d '{"currentPassword":"'"${ARGOCD_PASSWORD}"'","newPassword":"'"${FAWKES_LOCAL_PASSWORD}"'"}' \
            "${proxy_base}/api/v1/account/password")
          if [[ "${http_status}" == "200" ]]; then
            ARGOCD_PASSWORD="${FAWKES_LOCAL_PASSWORD}"
          else
            echo "[WARN] Password change via API proxy did not succeed (HTTP ${http_status}) - keeping initial password." >&2
          fi
        else
          echo "[WARN] Could not obtain ArgoCD auth token via API proxy; keeping initial password." >&2
        fi
        if [[ -f /tmp/fawkes-kubectl-proxy.pid ]]; then
          kill "$(cat /tmp/fawkes-kubectl-proxy.pid)" > /dev/null 2>&1 || true
          rm -f /tmp/fawkes-kubectl-proxy.pid || true
        fi
      fi
      set -e
      if [[ -f /tmp/fawkes-argocd-pf.pid ]]; then
        kill "$(cat /tmp/fawkes-argocd-pf.pid)" > /dev/null 2>&1 || true
        rm -f /tmp/fawkes-argocd-pf.pid || true
      fi
    else
      echo "[WARN] 'argocd' CLI not found; skipping automatic password change."
    fi
  fi
  local svc_ports_summary svc_scheme_summary svc_target_port_summary
  svc_ports_summary=$(kubectl -n "${ARGO_NS}" get svc argocd-server -o jsonpath='{.spec.ports[*].port}' 2> /dev/null || echo "")
  if echo "${svc_ports_summary}" | grep -qw 80; then
    svc_target_port_summary=80
    svc_scheme_summary="http"
  elif echo "${svc_ports_summary}" | grep -qw 443; then
    svc_target_port_summary=443
    svc_scheme_summary="https"
  else
    svc_target_port_summary=$(kubectl -n "${ARGO_NS}" get svc argocd-server -o jsonpath='{.spec.ports[0].port}' 2> /dev/null || echo 80)
    svc_scheme_summary="http"
  fi
  echo ""
  echo "==================== ArgoCD Credentials ===================="
  echo "URL:      ${svc_scheme_summary}://localhost:8080 (use port-forward below)"
  echo "Username: admin"
  if [[ "${ENV}" == "local" ]]; then
    echo "Password: the local default (FAWKES_LOCAL_PASSWORD), if it was set above"
  else
    echo "Password: kubectl -n ${ARGO_NS} get secret argocd-initial-admin-secret -o jsonpath='{.data.password}' | base64 -d"
  fi
  echo "============================================================"
  echo ""
}

ensure_argocd_workloads() {
  echo "🌐 Ensuring ArgoCD deployments are available..."
  # Dex is off in the base values.yaml, so it is waited on only where a cluster's
  # values turn it on: waiting on an absent Dex was a 300s timeout then a hard
  # failure on every run (KIND audit).
  local deps=(argocd-server argocd-repo-server argocd-application-controller)
  # A cluster whose values turn Dex on (k3s-lan, AKS) must not finish with sign-in broken.
  if kubectl -n "${ARGO_NS}" get deployment argocd-dex-server > /dev/null 2>&1; then
    deps+=(argocd-dex-server)
  fi
  for dep in "${deps[@]}"; do
    if ! wait_for_workload "${dep}" "${ARGO_NS}" 300; then
      error_exit "Deployment ${dep} failed to become available"
    fi
  done
}

wait_for_argocd_endpoints() {
  echo "⏳ Waiting for argocd-server service endpoints..."
  local ENDPOINTS_TIMEOUT=120
  local end=$((SECONDS + ENDPOINTS_TIMEOUT))
  while [[ ${SECONDS} -lt ${end} ]]; do
    if kubectl get endpoints argocd-server -n "${ARGO_NS}" -o jsonpath='{.subsets}' | grep -q .; then
      echo "✅ argocd-server has endpoints"
      return 0
    fi
    sleep 2
  done
  kubectl -n "${ARGO_NS}" get endpoints
  error_exit "argocd-server service has no endpoints after ${ENDPOINTS_TIMEOUT}s"
}

seed_applications() {
  echo "🌐 Applying bootstrap kustomization from platform/bootstrap..."
  kubectl apply -k "${ROOT_DIR}/platform/bootstrap"
  echo "✅ Bootstrap applied — ArgoCD will pick up Applications and sync."
}
