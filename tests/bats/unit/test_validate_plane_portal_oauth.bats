#!/usr/bin/env bats
# validate-plane-portal.sh checks the sign-in Secret Backstage reads, backstage-github-oauth, not an older name.

setup() {
  ROOT="$(cd "${BATS_TEST_DIRNAME}/../../.." && pwd)"
  stub="${BATS_TEST_TMPDIR}/bin"
  mkdir -p "$stub"
  cat > "$stub/kubectl" << 'STUB'
#!/usr/bin/env bash
case "$*" in
  *"get nodes"*) echo "${PROVIDER:-k3s://node}" ;;
  *"get secret ${SECRET:-none} "*)
    case "$*" in *jsonpath*clientID* | *jsonpath*github-client-id*) echo aWQ= ;; *jsonpath*) echo "${CLIENT_SECRET-c2VjcmV0}" ;; esac ;;
  *) exit 1 ;;
esac
STUB
  printf '#!/usr/bin/env bash\nexit 0\n' > "$stub/curl"
  chmod +x "$stub"/*
  export PATH="$stub:$PATH"
}

# The script's exit code covers every check, so read this check's line.
oauth_line() {
  run bash "$ROOT/scripts/validate-plane-portal.sh" --report "${BATS_TEST_TMPDIR}/report.json"
  line="$(jq -r '.tests[] | select(.name == "GitHub OAuth Config") | .status' "${BATS_TEST_TMPDIR}/report.json")"
}

@test "passes with the Secret Backstage reads" {
  SECRET=backstage-github-oauth oauth_line
  [ "$line" = PASS ]
}

@test "the old Secret name doesn't count" {
  SECRET=backstage-oauth-credentials oauth_line
  [ "$line" = WARN ]
}

@test "on AKS a missing Secret fails" {
  PROVIDER=azure:///subscriptions/x oauth_line
  [ "$line" = FAIL ]
}

@test "on AKS an empty client secret fails" {
  PROVIDER=azure:///subscriptions/x SECRET=backstage-github-oauth CLIENT_SECRET="" oauth_line
  [ "$line" = FAIL ]
}
