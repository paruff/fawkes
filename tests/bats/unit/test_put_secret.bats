#!/usr/bin/env bats
# scripts/put-secret.sh against stubbed kubectl and bao (#2380). Same stubs as
# test_store_secrets.bats: `kubectl exec ... -- <cmd>` runs locally.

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
  *"create token"*) printf "jwt-for-test" ;; # like kubectl: no trailing newline
  *"get secret"*)
    f="$EXISTING/${2}_${5}"
    [[ -f "$f" ]] || exit 1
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

put() { run bash "$ROOT/scripts/put-secret.sh" "$@"; }
value() { jq -r ".\"$2\"" "$STORE/$1"; }

@test "stores values from a file, stdin and the command line" {
  printf 'from-file' > "$BATS_TEST_TMPDIR/f"
  run bash -c "printf from-stdin | bash '$ROOT/scripts/put-secret.sh' fawkes demo a=@$BATS_TEST_TMPDIR/f b=- c=plain"
  [ "$status" -eq 0 ]
  [ "$(value fawkes_demo a)" = from-file ]
  [ "$(value fawkes_demo b)" = from-stdin ]
  [ "$(value fawkes_demo c)" = plain ]
}

@test "replaces a stored value: the owner runs it on purpose" {
  put fawkes demo token=old
  put fawkes demo token=new
  [ "$status" -eq 0 ]
  [ "$(value fawkes_demo token)" = new ]
}

@test "refuses an empty value and stores nothing" {
  put fawkes demo token=
  [ "$status" -ne 0 ]
  [ -z "$(ls "$STORE")" ]
}

@test "needs a namespace, a name and at least one key" {
  put fawkes demo
  [ "$status" -eq 2 ]
}

@test "rejects a key with no value, an empty key and two stdin values" {
  put fawkes demo token
  [ "$status" -eq 2 ]
  put fawkes demo =v
  [ "$status" -eq 2 ]
  run bash -c "printf x | bash '$ROOT/scripts/put-secret.sh' fawkes demo a=- b=-"
  [ "$status" -eq 2 ]
  [ -z "$(ls "$STORE")" ]
}

@test "rejects a namespace or name that is not a Kubernetes name" {
  put 'x;id' demo token=v
  [ "$status" -ne 0 ]
  [ -z "$(ls "$STORE")" ]
}
