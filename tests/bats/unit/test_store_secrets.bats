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
[[ -n "${BAO_FAIL:-}" && "$1 $2" == "kv get" ]] && exit 1
case "$1 $2" in
  "write -field=token") [[ "$(cat)" == "jwt-for-test" ]] && echo "tok" || exit 2 ;;
  "kv get") [[ -f "$STORE/${4//\//_}" ]] || exit 2 ;;
  "kv put") cat > "$STORE/${4//\//_}" ;;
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
  [ "$(find "$STORE" -type f | wc -l | tr -d ' ')" -eq 18 ]
  [ "$(value fawkes_db-backstage-credentials password | wc -c)" -eq 49 ]
  [ "$(value fawkes_smart-alerting-secrets alerting-api-token | wc -c)" -eq 65 ]
  [ "$(value fawkes_space-metrics-secrets api-token | wc -c)" -eq 65 ]
  [ "$(value fawkes_sonarqube-monitoring passcode | wc -c)" -eq 49 ]
  [[ "$(value fawkes_db-backstage-credentials uri)" == *"$(value fawkes_db-backstage-credentials password)"* ]]
  [ "$(value monitoring_grafana-admin admin-user)" = admin ]
  [ "$(value fawkes_github-webhook-secret secretToken | wc -c)" -eq 41 ]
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
  [ "$(find "$STORE" -type f | wc -l | tr -d ' ')" -eq 18 ]
}

@test "gives up, writing nothing, if the pod never appears" {
  POD_AFTER=999999 OPENBAO_POLL=0 OPENBAO_APPEAR_TRIES=3 store
  [ "$status" -ne 0 ]
  [[ "$output" == *"openbao-0 was not created"* ]]
  [ -z "$(ls "$STORE")" ]
}
