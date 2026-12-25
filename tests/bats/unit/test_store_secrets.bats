#!/usr/bin/env bats
# scripts/store-secrets.sh against stubbed kubectl, bao and openssl (#2380, #2518).
# The kubectl stub runs `exec ... -- <cmd>` locally, so the in-pod script is tested too.

bats_require_minimum_version 1.5.0

setup() {
  ROOT="$(cd "${BATS_TEST_DIRNAME}/../../.." && pwd)"
  export STORE="${BATS_TEST_TMPDIR}/store" EXISTING="${BATS_TEST_TMPDIR}/existing"
  mkdir -p "$STORE" "$EXISTING"
  stub="${BATS_TEST_TMPDIR}/bin"
  mkdir -p "$stub"
  cat > "$stub/kubectl" << 'STUB'
#!/usr/bin/env bash
args=("$@")
for i in "${!args[@]}"; do
  if [[ "${args[$i]}" == "--" ]]; then exec "${args[@]:$((i + 1))}"; fi
done
case "$*" in
  *"get pod openbao-0"*)
    # Argo CD may not have created the pod yet: absent for the first POD_AFTER asks.
    n=$(($(cat "$STORE.asks" 2> /dev/null || echo 0) + 1))
    echo "$n" > "$STORE.asks"
    [[ $n -gt ${POD_AFTER:-0} ]] || exit 1
    ;;
  *"wait --for=condition=Ready pod/openbao-0"*)
    [[ $(cat "$STORE.asks" 2> /dev/null || echo 0) -gt ${POD_AFTER:-0} ]] || {
      echo 'Error from server (NotFound): pods "openbao-0" not found' >&2
      exit 1
    }
    ;;
  *"create token"*) printf "jwt-for-test" ;; # like kubectl: no trailing newline
  *"get secret"*)
    if [[ -n "${KUBE_FAIL:-}" ]]; then
      echo "Unable to connect to the server: i/o timeout" >&2
      exit 1
    fi
    f="$EXISTING/${2}_${5}"
    [[ -f "$f" ]] || {
      echo "Error from server (NotFound): secrets \"$5\" not found" >&2
      exit 1
    }
    [[ "$*" == *"-o json"* ]] && cat "$f"
    ;;
esac
exit 0
STUB
  cat > "$stub/bao" << 'STUB'
#!/usr/bin/env bash
# The key is the first non-flag argument: `bao kv [-mount=secret] get|put [-cas=0] <key> -`.
kvfile() {
  local a
  for a in "$@"; do
    case "$a" in kv | get | put | -*) ;; *) printf '%s' "${a//\//_}"; return ;; esac
  done
}
# The real CLI exits 2 for a missing key and for every API error alike; only the message differs.
[[ -n "${BAO_FAIL:-}" && "$1 $2" == "kv get" ]] && { echo "Code: 403. Errors: * permission denied" >&2; exit 2; }
case "$1 $2" in
  "write -field=token") [[ "$(cat)" == "jwt-for-test" ]] && echo "tok" || exit 2 ;;
  "kv get") [[ -f "$STORE/$(kvfile "$@")" ]] || { echo "No value found at secret/data/$(kvfile "$@")" >&2; exit 2; } ;;
  "kv put")
    f="$STORE/$(kvfile "$@")"
    if [[ "$*" == *-cas=0* ]]; then
      # BAO_CAS_CONFLICT=<key>: a concurrent writer landed the value first.
      if [[ -n "${BAO_CAS_CONFLICT:-}" && "$f" == "$STORE/${BAO_CAS_CONFLICT//\//_}" ]]; then
        printf '{"admin-user":"concurrent-writer","admin-password":"concurrent-secret"}' > "$f"
        exit 1
      fi
      # BAO_CAS_PUTFAIL=<key>: the put fails and the value is nowhere to be re-read.
      if [[ -n "${BAO_CAS_PUTFAIL:-}" && "$f" == "$STORE/${BAO_CAS_PUTFAIL//\//_}" ]]; then
        exit 1
      fi
    fi
    cat > "$f"
    ;;
esac
STUB
  cat > "$stub/openssl" << 'STUB'
#!/usr/bin/env bash
[[ -z "${OPENSSL_FAIL:-}" ]] || exit 1
head -c "$3" /dev/urandom | od -An -tx1 | tr -d ' \n'
STUB
  chmod +x "$stub"/*
  export PATH="$stub:$PATH"
}

store() { run bash "$ROOT/scripts/store-secrets.sh"; }
value() { jq -r ".\"$2\"" "$STORE/$1"; }

@test "stores every generated secret with non-empty values" {
  store
  [ "$status" -eq 0 ]
  [ "$(find "$STORE" -type f | wc -l | tr -d ' ')" -eq 23 ]
  [ "$(value fawkes_db-backstage-credentials password | wc -c)" -eq 49 ]
  [ "$(value fawkes_smart-alerting-secrets alerting-api-token | wc -c)" -eq 65 ]
  [ "$(value fawkes_space-metrics-secrets api-token | wc -c)" -eq 65 ]
  [ "$(value fawkes_sonarqube-monitoring passcode | wc -c)" -eq 49 ]
  [[ "$(value fawkes_db-backstage-credentials uri)" == *"$(value fawkes_db-backstage-credentials password)"* ]]
  [ "$(value monitoring_grafana-admin admin-user)" = admin ]
  [ "$(value fawkes_github-webhook-secret secretToken | wc -c)" -eq 41 ]
}

@test "argocd-dex-test-users gets a password and a Dex-readable bcrypt hash per test user" {
  store
  [ "$status" -eq 0 ]
  for role in developer approver outsider; do
    [ "$(value argocd_argocd-dex-test-users "${role}-password" | wc -c)" -eq 49 ]
    [[ "$(value argocd_argocd-dex-test-users "${role}-hash")" =~ ^\$2a\$10\$.{53}$ ]]
  done
}

@test "Backstage gets a client secret for Dex and its own session secret (#3463)" {
  store
  [ "$status" -eq 0 ]
  [[ "$(value argocd_argocd-backstage-dex clientSecret)" =~ ^[0-9a-f]{64}$ ]]
  [[ "$(value fawkes_backstage-session AUTH_SESSION_SECRET)" =~ ^[0-9a-f]{64}$ ]]
  [ "$(value argocd_argocd-backstage-dex clientSecret)" != "$(value fawkes_backstage-session AUTH_SESSION_SECRET)" ]
}

@test "unleash-secret gets a generated admin password and tokens in Unleash's format (#2717)" {
  store
  [ "$status" -eq 0 ]
  [ "$(value fawkes_unleash-secret ADMIN_PASSWORD | wc -c)" -eq 49 ]
  [[ "$(value fawkes_unleash-secret INIT_ADMIN_API_TOKENS)" =~ ^\*:\*\.[0-9a-f]{64}$ ]]
  [[ "$(value fawkes_unleash-secret INIT_CLIENT_API_TOKENS)" =~ ^\*:development\.[0-9a-f]{64}$ ]]
}

@test "a value already in OpenBao is never replaced" {
  store
  before="$(value fawkes_db-backstage-credentials password)"
  store
  [ "$status" -eq 0 ]
  [ "$(value fawkes_db-backstage-credentials password)" = "$before" ]
  [[ "$output" == *"keep    fawkes/db-backstage-credentials"* ]]
}

@test "a Kubernetes Secret that predates OpenBao is copied unchanged" {
  printf '{"data":{"password":"%s","username":"%s"}}' "$(printf old | base64)" "$(printf u | base64)" \
    > "$EXISTING/fawkes_db-vsm-credentials"
  store
  [ "$status" -eq 0 ]
  [ "$(value fawkes_db-vsm-credentials password)" = old ]
  [[ "$output" == *"copied  fawkes/db-vsm-credentials"* ]]
}

@test "an OpenBao read error stops the run and writes nothing" {
  BAO_FAIL=1 store
  [ "$status" -ne 0 ]
  [ -z "$(ls "$STORE")" ]
}

@test "an openssl failure stores no empty value (#2518)" {
  OPENSSL_FAIL=1 store
  [ "$status" -ne 0 ]
  [ -z "$(ls "$STORE")" ]
}

@test "an API error reading an existing Secret stops the run: no new password" {
  KUBE_FAIL=1 store
  [ "$status" -ne 0 ]
  [ -z "$(ls "$STORE")" ]
}

@test "waits for a pod Argo CD has not created yet (fresh cluster)" {
  POD_AFTER=2 OPENBAO_POLL=0 store
  [ "$status" -eq 0 ]
  [ "$(find "$STORE" -type f | wc -l | tr -d ' ')" -eq 23 ]
}

@test "gives up, writing nothing, if the pod never appears" {
  POD_AFTER=999999 OPENBAO_POLL=0 OPENBAO_APPEAR_TRIES=3 store
  [ "$status" -ne 0 ]
  [[ "$output" == *"openbao-0 was not created"* ]]
  [ -z "$(ls "$STORE")" ]
}

@test "a create-only write that loses a race keeps the concurrent value" {
  BAO_CAS_CONFLICT=monitoring/grafana-admin store
  [ "$status" -eq 0 ]
  [[ "$output" == *"keep    monitoring/grafana-admin (stored concurrently)"* ]]
  [ "$(value monitoring_grafana-admin admin-user)" = concurrent-writer ]
}

@test "a create-only write that cannot be re-read stops the run" {
  BAO_CAS_PUTFAIL=monitoring/grafana-admin store
  [ "$status" -ne 0 ]
  [[ "$output" == *"cannot store monitoring/grafana-admin in OpenBao"* ]]
}

@test "a failed read never copies an old Kubernetes Secret over the stored value" {
  store
  [ "$status" -eq 0 ]
  printf '{"admin-user":"admin","admin-password":"rotated"}' > "$STORE/monitoring_grafana-admin"
  printf '{"data":{"admin-user":"YWRtaW4=","admin-password":"b2xk"}}' > "$EXISTING/monitoring_grafana-admin"
  BAO_FAIL=1 store
  [ "$status" -ne 0 ]
  [[ "$output" == *"cannot read monitoring/grafana-admin from OpenBao"*"permission denied"* ]]
  [ "$(value monitoring_grafana-admin admin-password)" = rotated ]
}

@test "copying a Kubernetes Secret keeps a value stored in the meantime" {
  printf '{"data":{"admin-user":"YWRtaW4=","admin-password":"b2xk"}}' > "$EXISTING/monitoring_grafana-admin"
  BAO_CAS_CONFLICT=monitoring/grafana-admin store
  [ "$status" -eq 0 ]
  [[ "$output" == *"keep    monitoring/grafana-admin (stored concurrently)"* ]]
  [ "$(value monitoring_grafana-admin admin-password)" = concurrent-secret ]
}
