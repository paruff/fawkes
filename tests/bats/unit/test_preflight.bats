#!/usr/bin/env bats
# scripts/preflight.sh: is Fawkes ready for a test run or a deployment? Every failed check names its fix.
# kubectl, curl, az and terraform are stubbed; no cluster is reached and no secret value exists to print.

bats_require_minimum_version 1.5.0

setup() {
  SCRIPT="${BATS_TEST_DIRNAME}/../../../scripts/preflight.sh"
  export LOG="${BATS_TEST_TMPDIR}/calls.log"
  mkdir -p "${BATS_TEST_TMPDIR}/bin"

  cat > "${BATS_TEST_TMPDIR}/bin/kubectl" << 'STUB'
#!/usr/bin/env bash
echo "kubectl $*" >> "$LOG"
args="$*"
ctx=$(sed -nE 's/.*--context ([^ ]+).*/\1/p' <<< "$args")
case "$args" in
  "config get-contexts -o name") printf '%b\n' "${CONTEXTS:-fawkes-dev-aks\nk3s-lan}"; exit 0 ;;
esac
[[ " ${UNREACHABLE:-} " == *" $ctx "* ]] && { echo "Unable to connect to the server: i/o timeout" >&2; exit 1; }
case "$args" in
  *"get --raw /readyz"*) echo ok ;;
  *"get nodes --no-headers"*) printf '%b\n' "${NODES:-n1 Ready <none> 10d v1.31.1}" ;;
  *"get node "*) [[ "$args" == *" ${TAINTED:-none} "* ]] && echo "fawkes.io/intermittent" ;;
  *"get applications.argoproj.io"*) printf '%b\n' "${APPS:-argocd Synced Healthy}" ;;
  *"get clustersecretstore openbao"*) echo "${STORE:-True}" ;;
  *"get clustersecretstores.external-secrets.io"*)
    [[ -n "${STORES_ERROR:-}" ]] && { echo "Error from server (Forbidden): clustersecretstores is forbidden" >&2; exit 1; }
    printf '%b\n' "${STORES:-openbao True Valid}"
    ;;
  *"get externalsecrets.external-secrets.io"*) printf '%b\n' "${SECRETS:-monitoring/grafana-admin True SecretSynced}" ;;
  *"get externalsecret.external-secrets.io "*) printf '%s\n' "${REMOTE_KEY:-}" ;;
  *"get deploy argocd-dex-server"*) echo "${DEX_READY:-1}" ;;
  *"get configmap argocd-cm"*) printf '%s\n' "${DEX_CONFIG-hash: \$argocd-dex-test-users:developer-hash}" ;;
  *"get secret argocd-dex-test-users"*)
    [[ "$args" == *"go-template="* ]] || { echo "SUPERSECRETVALUE"; exit 0; }
    [[ -n "${DEX_SECRET_MISSING:-}" ]] && { echo 'Error from server (NotFound): secrets "argocd-dex-test-users" not found' >&2; exit 1; }
    printf '%b\n' "${DEX_KEYS:-approver-hash\napprover-password\ndeveloper-hash\ndeveloper-password\noutsider-hash\noutsider-password}"
    ;;
  *"get deploy kyverno-admission-controller"*) echo "${KYVERNO_READY:-1}" ;;
  *"get clusterpolicies.kyverno.io"*) printf '%b\n' "${POLICIES:-require-labels True}" ;;
  *"get certificates.cert-manager.io"*) printf '%b\n' "${CERTS:-argocd/argocd-tls True}" ;;
  *"get ingress -A"*) printf '%b\n' "${INGRESSES:-argocd argocd-server argocd.example.test}" ;;
  *"services/backstage:7007/proxy/.backstage/health/v1/readiness"*)
    [[ -n "${BACKSTAGE_DOWN:-}" ]] && { echo "Error from server (ServiceUnavailable)" >&2; exit 1; }
    echo '{"status":"ok"}'
    ;;
  *) echo "unexpected kubectl call: $*" >&2; exit 1 ;;
esac
exit 0
STUB

  cat > "${BATS_TEST_TMPDIR}/bin/curl" << 'STUB'
#!/usr/bin/env bash
echo "curl $*" >> "$LOG"
printf '%s' "${CURL_CODE:-200}"
STUB

  cat > "${BATS_TEST_TMPDIR}/bin/az" << 'STUB'
#!/usr/bin/env bash
echo "az $*" >> "$LOG"
[[ -z "${AZ_LOGGED_OUT:-}" ]]
STUB

  cat > "${BATS_TEST_TMPDIR}/bin/terraform" << 'STUB'
#!/usr/bin/env bash
echo "terraform $*" >> "$LOG"
[[ "$*" == *" plan "* ]] && echo "Plan: 0 to add, 1 to change, 0 to destroy."
exit "${TF_PLAN_EXIT:-0}"
STUB

  for tool in jq python3 pytest openssl htpasswd; do
    command -v "$tool" > /dev/null 2>&1 || printf '#!/usr/bin/env bash\nexit 0\n' > "${BATS_TEST_TMPDIR}/bin/$tool"
  done
  chmod +x "${BATS_TEST_TMPDIR}/bin/"*
  export PATH="${BATS_TEST_TMPDIR}/bin:${PATH}"
  export REQUIRED_APPS_FILE=/nonexistent PREFLIGHT_OPTIONAL_SECRETS=""
}

@test "everything ready for a test run on both clusters: exit 0" {
  run "$SCRIPT" --for test
  [ "$status" -eq 0 ]
  [[ "$output" == *"Fawkes is ready for test"* ]]
  [[ "$output" != *"FAIL"* ]]
}

@test "a missing kube context fails and says how to get the credentials" {
  CONTEXTS="k3s-lan" run "$SCRIPT" --cluster aks
  [ "$status" -eq 1 ]
  [[ "$output" == *"FAIL"*"fawkes-dev-aks"* ]]
  [[ "$output" == *"fix: az aks get-credentials -g fawkes-dev-rg -n fawkes-dev-aks"* ]]
}

@test "an unreachable cluster fails once and skips its other checks" {
  UNREACHABLE="k3s-lan" run "$SCRIPT" --cluster lan
  [ "$status" -eq 1 ]
  [[ "$output" == *"FAIL"*"k3s-lan"*"did not answer"* ]]
  ! grep -q "get nodes" "$LOG"
}

@test "an unsynced generated secret: the fix runs store-secrets.sh on that cluster" {
  SECRETS="fawkes/unleash-secret False SecretSyncedError" run "$SCRIPT" --cluster lan
  [ "$status" -eq 1 ]
  [[ "$output" == *"FAIL"*"fawkes/unleash-secret"*"SecretSyncedError"* ]]
  [[ "$output" == *"fix: kubectl config use-context k3s-lan && ./scripts/store-secrets.sh"* ]]
}

@test "an unsynced hand-put secret: the fix is the documented put-secret.sh line" {
  SECRETS="kyverno/ghcr-pull-creds False SecretSyncedError" run "$SCRIPT" --cluster aks
  [ "$status" -eq 1 ]
  [[ "$output" == *"fix: kubectl config use-context fawkes-dev-aks && "*"put-secret.sh kyverno ghcr-pull-creds .dockerconfigjson=-"* ]]
}

@test "a secret that reads another secret's OpenBao path: the fix stores that path" {
  # monitoring/grafana-dex-oauth reads argocd/argocd-grafana-dex, which store-secrets.sh generates.
  SECRETS="monitoring/grafana-dex-oauth False SecretSyncedError" REMOTE_KEY="argocd/argocd-grafana-dex" \
    run "$SCRIPT" --cluster lan
  [ "$status" -eq 1 ]
  [[ "$output" == *"FAIL"*"monitoring/grafana-dex-oauth"* ]]
  [[ "$output" == *"fix: kubectl config use-context k3s-lan && ./scripts/store-secrets.sh"* ]]
  [[ "$output" == *"-n monitoring describe externalsecret grafana-dex-oauth"* ]]
  [[ "$output" != *"put-secret.sh"* ]]
}

@test "a secret that reads an undocumented hand-put path: put-secret.sh names that path" {
  SECRETS="monitoring/copy False SecretSyncedError" REMOTE_KEY="fawkes/original" run "$SCRIPT" --cluster lan
  [ "$status" -eq 1 ]
  [[ "$output" == *"put-secret.sh fawkes original <key>=-"*"-n monitoring describe externalsecret copy"* ]]
}

@test "an optional secret that is not synced only warns" {
  SECRETS="monitoring/alertmanager-slack-webhook False SecretSyncedError" \
    PREFLIGHT_OPTIONAL_SECRETS="monitoring/alertmanager-slack-webhook" run "$SCRIPT" --cluster lan
  [ "$status" -eq 0 ]
  [[ "$output" == *"WARN"*"alertmanager-slack-webhook"* ]]
}

@test "the GitHub OAuth secrets only warn on the LAN, which has no OAuth app" {
  SECRETS="argocd/argocd-github-oauth False SecretSyncedError\nfawkes/backstage-github-oauth False SecretSyncedError\nmonitoring/grafana-github-oauth False SecretSyncedError" \
    run "$SCRIPT" --cluster lan
  [ "$status" -eq 0 ]
  [[ "$output" == *"WARN"*"argocd/argocd-github-oauth"*"(optional)"* ]]
  [[ "$output" == *"WARN"*"fawkes/backstage-github-oauth"*"(optional)"* ]]
  [[ "$output" == *"WARN"*"monitoring/grafana-github-oauth"*"(optional)"* ]]
  [[ "$output" != *"FAIL"* ]]
}

@test "the GitHub OAuth secrets still block on AKS, where people sign in with GitHub" {
  SECRETS="argocd/argocd-github-oauth False SecretSyncedError" run "$SCRIPT" --cluster aks
  [ "$status" -eq 1 ]
  [[ "$output" == *"FAIL"*"argocd/argocd-github-oauth"*"SecretSyncedError"* ]]
}

@test "on the LAN a secret outside the OAuth list still blocks" {
  SECRETS="fawkes/sonarqube-scan-token False SecretSyncedError" run "$SCRIPT" --cluster lan
  [ "$status" -eq 1 ]
  [[ "$output" == *"FAIL"*"fawkes/sonarqube-scan-token"* ]]
}

@test "a ClusterSecretStore that is not ready blocks, and the fix names it" {
  STORES="openbao True Valid\nopenbao-staging False InvalidProviderConfig" run "$SCRIPT" --cluster aks
  [ "$status" -eq 1 ]
  [[ "$output" == *"FAIL"*"store openbao-staging"*"InvalidProviderConfig"* ]]
  [[ "$output" == *"fix: kubectl --context fawkes-dev-aks describe clustersecretstore openbao-staging"* ]]
}

@test "every ClusterSecretStore ready: no store failure" {
  STORES="openbao True Valid\nopenbao-staging True Valid" run "$SCRIPT" --cluster aks
  [ "$status" -eq 0 ]
  [[ "$output" == *"PASS"*"secret stores"*"all 2 ClusterSecretStores ready"* ]]
}

@test "ClusterSecretStores that cannot be listed fail, not pass silently" {
  STORES_ERROR=1 run "$SCRIPT" --cluster aks
  [ "$status" -eq 1 ]
  [[ "$output" == *"FAIL"*"secret stores"*"cannot list"* ]]
}

@test "a Dex test user key is missing: a test run is blocked, and the value is never read" {
  DEX_KEYS="developer-hash\ndeveloper-password" run "$SCRIPT" --for test --cluster lan
  [ "$status" -eq 1 ]
  [[ "$output" == *"FAIL"*"approver-hash"* ]]
  [[ "$output" != *"SUPERSECRETVALUE"* ]]
  ! grep -E "get secret" "$LOG" | grep -v "go-template=" | grep -q .
}

@test "Dex has no test login: blocks a test run, only warns for a deploy" {
  DEX_CONFIG="" run "$SCRIPT" --for test --cluster lan
  [ "$status" -eq 1 ]
  [[ "$output" == *"FAIL"*"Dex test login"*"ignite.sh --provider local --only-apps"* ]]
  DEX_CONFIG="" run "$SCRIPT" --for deploy --cluster lan
  [ "$status" -eq 0 ]
  [[ "$output" == *"WARN"*"Dex test login"* ]]
}

@test "a Kyverno policy is not ready: blocks a deploy, only warns for a test run" {
  POLICIES="require-labels True\nverify-images False" run "$SCRIPT" --for deploy --cluster lan
  [ "$status" -eq 1 ]
  [[ "$output" == *"FAIL"*"verify-images"* ]]
  POLICIES="require-labels True\nverify-images False" run "$SCRIPT" --for test --cluster lan
  [ "$status" -eq 0 ]
}

@test "a Degraded Argo CD application fails with the command to read why" {
  APPS="argocd Synced Healthy\nbackstage Synced Degraded" run "$SCRIPT" --cluster lan
  [ "$status" -eq 1 ]
  [[ "$output" == *"fix: kubectl --context k3s-lan -n argocd describe application backstage"* ]]
}

@test "Backstage not answering its readiness check fails" {
  BACKSTAGE_DOWN=1 run "$SCRIPT" --cluster lan
  [ "$status" -eq 1 ]
  [[ "$output" == *"FAIL"*"backstage"* ]]
}

@test "a front door answering 404 fails; one not reachable from here only warns" {
  CURL_CODE=404 run "$SCRIPT" --cluster lan
  [ "$status" -eq 1 ]
  [[ "$output" == *"FAIL"*"argocd.example.test"*"404"* ]]
  CURL_CODE=000 run "$SCRIPT" --cluster lan
  [ "$status" -eq 0 ]
  [[ "$output" == *"WARN"*"argocd.example.test"* ]]
}

@test "deploy on AKS: not signed in to Azure blocks it" {
  AZ_LOGGED_OUT=1 run "$SCRIPT" --for deploy --cluster aks
  [ "$status" -eq 1 ]
  [[ "$output" == *"fix: az login"* ]]
}

@test "deploy --plan: Terraform changes block it, and the plan never takes the lock or applies" {
  TF_PLAN_EXIT=2 run "$SCRIPT" --for deploy --cluster aks --plan
  [ "$status" -eq 1 ]
  [[ "$output" == *"FAIL"*"Plan: 0 to add, 1 to change"* ]]
  grep -q "terraform -chdir=.*infra/azure plan -lock=false -input=false -detailed-exitcode" "$LOG"
  ! grep -qE "terraform .*(apply|destroy|import)" "$LOG"
}

@test "only reads: every kubectl call is a get or a context listing" {
  run "$SCRIPT" --for deploy --plan
  [ "$status" -eq 0 ]
  while read -r line; do
    [[ "$line" == "kubectl config get-contexts -o name" ]] && continue
    [[ "$line" =~ ^kubectl\ --context\ [^\ ]+\ --request-timeout=[0-9]+s\ (-n\ [^\ ]+\ )?get\  ]] \
      || {
        echo "not a read: $line"
        false
      }
  done < <(grep '^kubectl' "$LOG")
}

@test "an unknown option is a usage error" {
  run "$SCRIPT" --for production
  [ "$status" -eq 64 ]
}
