#!/usr/bin/env bats
# scripts/token-whoami.sh against stubbed kubectl and curl (#2980). Every stubbed or wrapped
# command logs its arguments, so a token in a process argument fails the test too.

bats_require_minimum_version 1.5.0

setup() {
  ROOT="$(cd "${BATS_TEST_DIRNAME}/../../.." && pwd)"
  export ARGS="${BATS_TEST_TMPDIR}/args" SENT="${BATS_TEST_TMPDIR}/sent" SECRET="${BATS_TEST_TMPDIR}/secret"
  export EXPIRY="2027-03-01 00:00:00 UTC" SCOPES="repo, read:org" USER_CODE=200
  touch "$ARGS" "$SENT"
  # Built here, not written out, so no secret scanner sees a token in this file.
  BODY="$(printf 'Zq7%.0s' {1..12})"
  export TOKEN="ghp_$BODY"
  stub="${BATS_TEST_TMPDIR}/bin"
  mkdir -p "$stub"
  cat > "$stub/kubectl" << 'STUB'
#!/usr/bin/env bash
echo "kubectl $*" >> "$ARGS"
[[ -f "$SECRET" ]] || { echo 'Error from server (NotFound): secrets "demo" not found' >&2; exit 1; }
cat "$SECRET"
STUB
  # Like api.github.com, but it also echoes the token back in a header, which must not be shown.
  cat > "$stub/curl" << 'STUB'
#!/usr/bin/env bash
echo "curl $*" >> "$ARGS"
cat >> "$SENT"
[[ -z "${CURL_FAIL:-}" ]] || { echo "curl: (6) Could not resolve host" >&2; printf 000; exit 6; }
case "${!#}" in
  */user) code="$USER_CODE" ;;
  */repos/uFawkes/fawkes/pulls) code=200 ;;
  *) code=404 ;;
esac
printf 'HTTP/2 %s\r\nx-echo: %s\r\n' "$code" "$TOKEN"
[[ -z "$SCOPES" ]] || printf 'x-oauth-scopes: %s\r\n' "$SCOPES"
[[ -z "$EXPIRY" ]] || printf 'GitHub-Authentication-Token-Expiration: %s\r\n' "$EXPIRY"
printf '\r\n%s' "$code"
STUB
  # The real jq, with its arguments logged.
  printf '#!/usr/bin/env bash\necho "jq $*" >> "$ARGS"\nexec %q "$@"\n' "$(command -v jq)" > "$stub/jq"
  chmod +x "$stub"/*
  export PATH="$stub:$PATH"
}

# secret <key> <value> ...: what `kubectl get secret -o json` returns.
secret() {
  local json='{"data":{}}'
  while [[ $# -gt 0 ]]; do
    json="$(jq -c --arg k "$1" --arg v "$2" '.data[$k] = ($v | @base64)' <<< "$json")"
    shift 2
  done
  printf '%s' "$json" > "$SECRET"
  : > "$ARGS"
}
whoami() { run bash "$ROOT/scripts/token-whoami.sh" "$@"; }

# Neither the token, its body nor its base64 form is in the output or in any process argument.
assert_no_leak() {
  local form
  for form in "$TOKEN" "$BODY" "$(printf '%s' "$TOKEN" | base64 -w0)"; do
    [[ "$output" != *"$form"* ]] || return 1
    ! grep -qF -- "$form" "$ARGS" || return 1
  done
}

@test "prints the key, prefix, expiry and scopes, and never the token" {
  secret token "$TOKEN"
  whoami fawkes demo
  [ "$status" -eq 0 ]
  [[ "$output" == *"key:     token"* ]]
  [[ "$output" == *"prefix:  ghp_"* ]]
  [[ "$output" == *"expiry:  2027-03-01 00:00:00 UTC"* ]]
  [[ "$output" == *"scopes:  repo, read:org"* ]]
  grep -qF "Bearer $TOKEN" "$SENT" # it was really used, so the check below means something
  assert_no_leak
}

@test "prints the pulls status of each repo argument" {
  secret token "$TOKEN"
  whoami fawkes demo uFawkes/fawkes other/private
  [ "$status" -eq 0 ]
  [[ "$output" == *"GET /repos/uFawkes/fawkes/pulls: 200"* ]]
  [[ "$output" == *"GET /repos/other/private/pulls: 404"* ]]
  assert_no_leak
}

@test "does not print the token under bash -x" {
  secret token "$TOKEN"
  run bash -x "$ROOT/scripts/token-whoami.sh" fawkes demo uFawkes/fawkes
  [ "$status" -eq 0 ]
  grep -qF "Bearer $TOKEN" "$SENT"
  assert_no_leak
}

@test "a rejected token shows 401 and no leak" {
  export USER_CODE=401 EXPIRY="" SCOPES=""
  secret token "$TOKEN"
  whoami fawkes demo
  [ "$status" -eq 0 ]
  [[ "$output" == *"GET /user: 401"* ]]
  assert_no_leak
}

@test "says so when GitHub reports no expiry or scopes" {
  export EXPIRY="" SCOPES=""
  TOKEN="github_pat_$BODY"
  secret token "$TOKEN"
  whoami fawkes demo
  [ "$status" -eq 0 ]
  [[ "$output" == *"prefix:  github_pat_"* ]]
  [[ "$output" == *"expiry:  none reported"* ]]
  [[ "$output" == *"scopes:  none reported"* ]]
  assert_no_leak
}

@test "an empty scopes header reads as none reported" {
  export SCOPES=" "
  secret token "$TOKEN"
  whoami fawkes demo
  [[ "$output" == *"scopes:  none reported"* ]]
}

@test "never sends a value that is not a GitHub token to GitHub" {
  secret password "hunter-$BODY" broken "$TOKEN"$'\nurl = "https://example.com"'
  whoami fawkes demo
  [ "$status" -eq 1 ]
  [[ "$output" == *"password: not a GitHub token, not sent"* ]]
  [[ "$output" == *"broken: not a GitHub token, not sent"* ]]
  [ ! -s "$SENT" ]
  assert_no_leak
}

@test "checks every GitHub token in the Secret" {
  secret username someone a "$TOKEN" b "gho_$BODY"
  whoami fawkes demo
  [ "$status" -eq 0 ]
  [[ "$output" == *"key:     a"* && "$output" == *"key:     b"* ]]
  [[ "$output" == *"prefix:  gho_"* ]]
  assert_no_leak
}

@test "fails without a leak when GitHub cannot be reached" {
  export CURL_FAIL=1
  secret token "$TOKEN"
  whoami fawkes demo uFawkes/fawkes
  [ "$status" -eq 1 ]
  [[ "$output" == *"Could not resolve host"* ]]
  assert_no_leak
}

@test "fails with kubectl's error when the Secret cannot be read" {
  whoami fawkes demo
  [ "$status" -ne 0 ]
  [[ "$output" == *"NotFound"* ]]
}

@test "fails without quoting the value when the Secret cannot be decoded" {
  jq -cn --arg t "$TOKEN" '{data: {a: ($t | @base64), b: {x: $t}}}' > "$SECRET"
  : > "$ARGS"
  whoami fawkes demo
  [ "$status" -eq 1 ]
  [[ "$output" == *"cannot decode Secret fawkes/demo"* ]]
  [[ "$output" != *"${TOKEN:0:8}"* ]]
  assert_no_leak
}

@test "rejects missing arguments and a repo that is not owner/name" {
  whoami fawkes
  [ "$status" -eq 2 ]
  [[ "$output" == *"Usage: token-whoami.sh"* ]]
  secret token "$TOKEN"
  whoami fawkes demo 'fawkes?x=1'
  [ "$status" -eq 2 ]
  [ ! -s "$ARGS" ]
}
