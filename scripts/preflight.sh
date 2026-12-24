#!/usr/bin/env bash
# scripts/preflight.sh — is Fawkes ready? Checks the prerequisites of a test run or a deployment on
# each cluster and, for every one that is not ready, prints the step that fixes it.
# Read-only: kubectl get only, plain HTTPS requests, and with --plan a `terraform plan -lock=false`.
# It never changes a cluster, applies Terraform or prints a secret value (Secrets: key names only).
#
# Usage: scripts/preflight.sh [--for test|deploy] [--cluster aks|lan|all] [--plan]
#   AKS_CONTEXT (fawkes-dev-aks), LAN_CONTEXT (k3s-lan), PREFLIGHT_TIMEOUT (seconds, 10),
#   PREFLIGHT_OPTIONAL_SECRETS ("namespace/name ..." that only warn when not synced),
#   PREFLIGHT_LAN_OPTIONAL_SECRETS (the same, LAN only; default: the three GitHub OAuth secrets),
#   REQUIRED_APPS_FILE (LAN Argo CD applications that must be healthy; scripts/lib/lan-required-apps.txt)
# Exit: 0 ready (warnings allowed), 1 at least one blocking check failed, 64 usage error.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export PATH="$ROOT/.venv/bin:$PATH" # pytest lives in the checkout's venv
PURPOSE=test CLUSTER=all PLAN=false
TIMEOUT="${PREFLIGHT_TIMEOUT:-10}"
OPTIONAL_SECRETS=" ${PREFLIGHT_OPTIONAL_SECRETS-monitoring/alertmanager-slack-webhook} "
# The LAN has no GitHub OAuth app: its Dex has only the test users, and Backstage and Grafana start
# without their sign-in Secret. AKS signs people in with GitHub, so there they stay required.
LAN_OPTIONAL_SECRETS=" ${PREFLIGHT_LAN_OPTIONAL_SECRETS-argocd/argocd-github-oauth fawkes/backstage-github-oauth monitoring/grafana-github-oauth} "

usage() {
  sed -n 's/^# \{0,1\}//p' "$0" | sed -n '/^Usage/,/^Exit/p' >&2
  exit 64
}
while [[ $# -gt 0 ]]; do
  case "$1" in
    --for) PURPOSE="${2:-}" && shift 2 ;;
    --cluster) CLUSTER="${2:-}" && shift 2 ;;
    --plan) PLAN=true && shift ;;
    *) usage ;;
  esac
done
[[ "$PURPOSE" =~ ^(test|deploy)$ && "$CLUSTER" =~ ^(aks|lan|all)$ ]] || usage

fails=0 warns=0
pass() { printf 'PASS  %-30s %s\n' "$1" "$2"; }
skip() { printf 'SKIP  %-30s %s\n' "$1" "$2"; }
fail() { # <check> <detail> <fix>
  printf 'FAIL  %-30s %s\n      fix: %s\n' "$1" "$2" "$3"
  fails=$((fails + 1))
}
warn() { # <check> <detail> [fix]
  printf 'WARN  %-30s %s\n' "$1" "$2"
  if [[ -n "${3:-}" ]]; then printf '      fix: %s\n' "$3"; fi
  warns=$((warns + 1))
}
# blocking <test|deploy|both> ...: fail when the check blocks this purpose, warn otherwise.
blocking() {
  local for="$1"
  shift
  if [[ "$for" == both || "$for" == "$PURPOSE" ]]; then fail "$@"; else warn "$@"; fi
}

echo "== Local tools ($PURPOSE)"
tools=(kubectl jq curl)
[[ "$PURPOSE" == test ]] && tools+=(python3 pytest)
[[ "$PURPOSE" == deploy ]] && tools+=(terraform openssl htpasswd)
[[ "$PURPOSE" == deploy && "$CLUSTER" != lan ]] && tools+=(az)
for tool in "${tools[@]}"; do
  if command -v "$tool" > /dev/null 2>&1; then
    pass "tool $tool" "installed"
  else
    case "$tool" in
      pytest) hint="pip install -r requirements-dev.txt" ;;
      htpasswd) hint="macOS has it; Debian/Ubuntu: sudo apt-get install apache2-utils" ;;
      *) hint="./scripts/tools.sh install" ;;
    esac
    fail "tool $tool" "not installed" "$hint"
  fi
done
command -v kubectl > /dev/null 2>&1 || {
  echo "Fawkes is not ready for $PURPOSE: kubectl is missing, so no cluster was checked"
  exit 1
}

# The fix for an ExternalSecret that is not synced: generated values come from store-secrets.sh,
# hand-supplied ones from the put-secret.sh line in the docs. Both use the current kube context.
# The value to store is at the OpenBao path the ExternalSecret reads, which can be another secret's:
# monitoring/grafana-dex-oauth reads argocd/argocd-grafana-dex. Unreadable: assume its own name.
secret_fix() { # <context> <namespace> <name>
  local use="kubectl config use-context $1 &&" line file key ns="$2" name="$3"
  key=$(kubectl --context "$1" --request-timeout="${TIMEOUT}s" -n "$2" get externalsecret.external-secrets.io "$3" \
    -o jsonpath='{.spec.data[0].remoteRef.key}{.spec.dataFrom[0].extract.key}' 2> /dev/null) || key=""
  if [[ "$key" =~ ^([^/]+)/([^/]+)$ ]]; then ns="${BASH_REMATCH[1]}" name="${BASH_REMATCH[2]}"; fi
  if grep -qE "^store $ns $name " "$ROOT/scripts/store-secrets.sh"; then
    echo "$use ./scripts/store-secrets.sh (already stored? kubectl --context $1 -n $2 describe externalsecret $3)"
    return
  fi
  file=$(grep -rlE "put-secret\.sh $ns $name " "$ROOT/docs" 2> /dev/null | head -1) || file=""
  if [[ -n "$file" ]]; then
    line=$(grep -hoE "(\./)?scripts/put-secret\.sh $ns $name [^\`;]*" "$file" | head -1)
    echo "$use ${line% } (${file#"$ROOT"/})"
  else
    echo "$use ./scripts/put-secret.sh $ns $name <key>=- (key names: kubectl --context $1 -n $2 describe externalsecret $3)"
  fi
}

check_cluster() { # <aks|lan> <context>
  local name="$1" ctx="$2" reach_fix ctx_fix argo_fix
  k() { kubectl --context "$ctx" --request-timeout="${TIMEOUT}s" "$@"; }
  if [[ "$name" == aks ]]; then
    ctx_fix="az aks get-credentials -g fawkes-dev-rg -n fawkes-dev-aks --context $ctx"
    reach_fix="az aks show -g fawkes-dev-rg -n fawkes-dev-aks --query powerState (the API allows only your LAN address)"
    argo_fix="plan and apply infra/azure-argocd by hand (values-aks.yaml)"
  else
    ctx_fix="add the k3s kubeconfig as context $ctx (docs/runbooks/nas-runner)"
    reach_fix="start the LAN nodes, then: make check-lan-cluster"
    argo_fix="kubectl config use-context $ctx && ./scripts/ignite.sh --provider local --only-apps dev (adds values-lan.yaml)"
  fi
  echo "== Cluster $ctx ($PURPOSE)"

  if ! grep -qxF "$ctx" <<< "$(kubectl config get-contexts -o name 2> /dev/null)"; then
    fail "context" "$ctx is not in your kubeconfig" "$ctx_fix"
    return
  fi
  if ! k get --raw /readyz > /dev/null 2>&1; then
    fail "api" "$ctx did not answer within ${TIMEOUT}s; its other checks were skipped" "$reach_fix"
    return
  fi
  pass "api" "$ctx answers"

  local nodes node state ready=0
  nodes=$(k get nodes --no-headers 2> /dev/null) || nodes=""
  while read -r node state _; do
    [[ -n "$node" ]] || continue
    if [[ "$state" != *NotReady* ]]; then
      ready=$((ready + 1))
    elif grep -qxF fawkes.io/intermittent <<< "$(k get node "$node" -o jsonpath='{.spec.taints[*].key}' 2> /dev/null)"; then
      warn "node $node" "NotReady and tainted fawkes.io/intermittent: expected while it sleeps"
    else
      fail "node $node" "NotReady" "start it, or read why: kubectl --context $ctx describe node $node"
    fi
  done <<< "$nodes"
  if ((ready > 0)); then pass "nodes" "$ready Ready"; else fail "nodes" "no node is Ready" "$reach_fix"; fi

  local apps app sync health required="" list="${REQUIRED_APPS_FILE:-$ROOT/scripts/lib/lan-required-apps.txt}"
  apps=$(k -n argocd get applications.argoproj.io -o jsonpath='{range .items[*]}{.metadata.name}{" "}{.status.sync.status}{" "}{.status.health.status}{"\n"}{end}' 2> /dev/null) || apps=""
  if [[ -z "$apps" ]]; then
    fail "argocd" "no Argo CD applications" "$argo_fix"
  else
    if [[ "$name" == lan && -f "$list" ]]; then
      required=" $(grep -vE '^[[:space:]]*(#|$)' "$list" | tr '\n' ' ')"
      for app in $required; do
        grep -q "^$app " <<< "$apps" || fail "app $app" "required, not deployed (${list#"$ROOT"/})" "$argo_fix"
      done
    fi
    local healthy=0
    while read -r app sync health; do
      [[ -n "$app" ]] || continue
      local why="kubectl --context $ctx -n argocd describe application $app"
      case "$health" in
        Healthy) [[ "$sync" == Synced ]] && healthy=$((healthy + 1)) || warn "app $app" "$sync (Healthy)" "$why" ;;
        Degraded | Missing)
          if [[ -n "$required" && "$required " != *" $app "* ]]; then
            warn "app $app" "$health, not required on $ctx" "$why"
          else
            fail "app $app" "$health ($sync)" "$why"
          fi
          ;;
        *) warn "app $app" "${health:-no health} ($sync)" "$why" ;;
      esac
    done <<< "$apps"
    if [[ $(wc -l <<< "$apps") -eq "$healthy" ]]; then pass "argocd" "all $healthy applications Synced and Healthy"; fi
  fi

  if [[ "$(k get clustersecretstore openbao -o jsonpath='{.status.conditions[?(@.type=="Ready")].status}' 2> /dev/null)" == True ]]; then
    pass "openbao store" "External Secrets can read OpenBao"
  else
    fail "openbao store" "ClusterSecretStore openbao is not ready, so no secret syncs" \
      "kubectl --context $ctx describe clustersecretstore openbao; kubectl --context $ctx -n openbao get pods (never delete openbao-unseal-key)"
  fi

  # Every store, not only openbao: one that cannot log in keeps its Argo CD application Degraded (#3428).
  local stores sname sstatus sreason stores_total=0 stores_ready=0
  if stores=$(k get clustersecretstores.external-secrets.io -o jsonpath='{range .items[*]}{.metadata.name}{" "}{.status.conditions[?(@.type=="Ready")].status}{" "}{.status.conditions[?(@.type=="Ready")].reason}{"\n"}{end}' 2> /dev/null); then
    while read -r sname sstatus sreason; do
      [[ -n "$sname" ]] || continue
      stores_total=$((stores_total + 1))
      if [[ "$sstatus" == True ]]; then
        stores_ready=$((stores_ready + 1))
      elif [[ "$sname" != openbao ]]; then # openbao is reported above, with its own fix
        fail "store $sname" "${sreason:-not ready}" "kubectl --context $ctx describe clustersecretstore $sname"
      fi
    done <<< "$stores"
    if ((stores_ready == stores_total)); then pass "secret stores" "all $stores_total ClusterSecretStores ready"; fi
  else
    fail "secret stores" "cannot list ClusterSecretStores" "kubectl --context $ctx get clustersecretstores"
  fi

  local secrets ref status reason synced=0 total=0
  secrets=$(k get externalsecrets.external-secrets.io -A -o jsonpath='{range .items[*]}{.metadata.namespace}/{.metadata.name}{" "}{.status.conditions[?(@.type=="Ready")].status}{" "}{.status.conditions[?(@.type=="Ready")].reason}{"\n"}{end}' 2> /dev/null) || secrets=""
  while read -r ref status reason; do
    [[ -n "$ref" ]] || continue
    total=$((total + 1))
    if [[ "$status" == True ]]; then
      synced=$((synced + 1))
    elif [[ "$OPTIONAL_SECRETS" == *" $ref "* || ("$name" == lan && "$LAN_OPTIONAL_SECRETS" == *" $ref "*) ]]; then
      warn "secret $ref" "${reason:-not synced} (optional)" "$(secret_fix "$ctx" "${ref%/*}" "${ref#*/}")"
    else
      fail "secret $ref" "${reason:-not synced}" "$(secret_fix "$ctx" "${ref%/*}" "${ref#*/}")"
    fi
  done <<< "$secrets"
  if ((synced == total)); then pass "secrets" "all $total ExternalSecrets synced"; fi

  # Dex: Argo CD's sign-in, and on the dev clusters the test login the member journeys use.
  if [[ "$(k -n argocd get deploy argocd-dex-server -o jsonpath='{.status.availableReplicas}' 2> /dev/null)" -ge 1 ]] 2> /dev/null; then
    pass "dex" "argocd-dex-server available"
  else
    blocking test "dex" "argocd-dex-server is not available" "$argo_fix"
  fi
  if grep -qF '$argocd-dex-test-users' <<< "$(k -n argocd get configmap argocd-cm -o jsonpath='{.data.dex\.config}' 2> /dev/null)"; then
    local keys missing=() role part
    # go-template prints key names only: no value ever leaves kubectl.
    keys=$(k -n argocd get secret argocd-dex-test-users -o 'go-template={{range $k, $v := .data}}{{$k}}{{"\n"}}{{end}}' 2> /dev/null) || keys=""
    for role in developer approver outsider; do
      for part in hash password; do grep -qxF "$role-$part" <<< "$keys" || missing+=("$role-$part"); done
    done
    if ((${#missing[@]} == 0)); then
      pass "dex test users" "argocd-dex-test-users holds every hash and password"
    else
      blocking test "dex test users" "argocd/argocd-dex-test-users lacks ${missing[*]}" "$(secret_fix "$ctx" argocd argocd-dex-test-users)"
    fi
  else
    blocking test "Dex test login" "argocd-cm has no test users (the member journeys cannot sign in)" "$argo_fix"
  fi

  if [[ "$(k -n kyverno get deploy kyverno-admission-controller -o jsonpath='{.status.availableReplicas}' 2> /dev/null)" -ge 1 ]] 2> /dev/null; then
    pass "kyverno" "admission controller available"
  else
    blocking deploy "kyverno" "admission controller not available" "kubectl --context $ctx -n argocd describe application kyverno"
  fi
  local policy
  while read -r policy status; do
    [[ -n "$policy" && "$status" != True ]] || continue
    blocking deploy "policy $policy" "not Ready" "kubectl --context $ctx describe clusterpolicy $policy"
  done < <(k get clusterpolicies.kyverno.io -o jsonpath='{range .items[*]}{.metadata.name}{" "}{.status.conditions[?(@.type=="Ready")].status}{"\n"}{end}' 2> /dev/null || true)

  local cert
  while read -r cert status; do
    [[ -n "$cert" && "$status" != True ]] || continue
    warn "cert $cert" "not Ready" "kubectl --context $ctx -n ${cert%/*} describe certificate ${cert#*/}"
  done < <(k get certificates.cert-manager.io -A -o jsonpath='{range .items[*]}{.metadata.namespace}/{.metadata.name}{" "}{.status.conditions[?(@.type=="Ready")].status}{"\n"}{end}' 2> /dev/null || true)

  # Front doors (ADR-043): Argo CD, Grafana and Backstage.
  local ns ing host code
  while read -r ns ing host; do
    [[ "$ns" =~ ^(argocd|monitoring|fawkes)$ && -n "$host" ]] || continue
    [[ "$ns" != monitoring || "$ing" == *grafana* ]] || continue
    code=$(curl -sS -o /dev/null -w '%{http_code}' --max-time "$TIMEOUT" "https://$host/" 2> /dev/null) || code=000
    case "$code" in
      000) warn "https://$host" "not reachable from this machine" "" ;;
      404 | 5*) fail "https://$host" "answers $code" "kubectl --context $ctx -n $ns describe ingress $ing" ;;
      *) pass "https://$host" "answers $code" ;;
    esac
  done < <(k get ingress -A -o jsonpath='{range .items[*]}{.metadata.namespace}{" "}{.metadata.name}{" "}{.spec.rules[0].host}{"\n"}{end}' 2> /dev/null || true)
  if k get --raw "/api/v1/namespaces/fawkes/services/backstage:7007/proxy/.backstage/health/v1/readiness" > /dev/null 2>&1; then
    pass "backstage" "ready (in-cluster health check)"
  else
    fail "backstage" "not ready, or not deployed" "kubectl --context $ctx -n fawkes logs deploy/backstage --tail=50"
  fi
}

check_terraform() {
  echo "== Terraform infra/azure (deploy)"
  if [[ -f "$ROOT/infra/azure/fawkes-dev.auto.tfvars" ]]; then
    pass "dev tfvars" "infra/azure/fawkes-dev.auto.tfvars"
  else
    fail "dev tfvars" "missing: a plan without it tries to rebuild the cluster" "git checkout origin/main -- infra/azure/fawkes-dev.auto.tfvars"
  fi
  if ! az account show -o none > /dev/null 2>&1; then
    fail "azure login" "not signed in to Azure" "az login"
    return
  fi
  pass "azure login" "signed in"
  if [[ "$PLAN" != true ]]; then
    skip "terraform plan" "add --plan to compare infra/azure with the live state"
    return
  fi
  local out rc=0
  out=$(terraform -chdir="$ROOT/infra/azure" plan -lock=false -input=false -detailed-exitcode -no-color 2>&1) || rc=$?
  case "$rc" in
    0) pass "terraform plan" "no changes" ;;
    2) fail "terraform plan" "$(grep -m1 '^Plan:' <<< "$out" || echo 'changes')" "read it: terraform -chdir=infra/azure plan, then apply by hand" ;;
    *) fail "terraform plan" "could not plan (exit $rc)" "terraform -chdir=infra/azure init, then run the plan to read the error" ;;
  esac
}

[[ "$CLUSTER" == lan ]] || check_cluster aks "${AKS_CONTEXT:-fawkes-dev-aks}"
[[ "$CLUSTER" == aks ]] || check_cluster lan "${LAN_CONTEXT:-k3s-lan}"
[[ "$PURPOSE" == deploy && "$CLUSTER" != lan ]] && check_terraform

if ((fails > 0)); then
  echo "Fawkes is not ready for $PURPOSE: $fails blocking problem(s), $warns warning(s)"
  exit 1
fi
echo "Fawkes is ready for $PURPOSE ($CLUSTER clusters, $warns warning(s))"
