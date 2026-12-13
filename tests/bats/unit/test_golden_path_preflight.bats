#!/usr/bin/env bats
# scripts/golden-path-preflight.sh: one named line per onboarding grant, no token on the wire
# in an argument (#2981). kubectl, gh and curl are stubbed; nothing real is reached.

bats_require_minimum_version 1.5.0

setup() {
  SCRIPT="${BATS_TEST_DIRNAME}/../../../scripts/golden-path-preflight.sh"
  export APP="paruff/demo-fawkes-path" GITOPS="paruff/demo-fawkes-path-gitops"
  export TOKEN="the-stub-pat"
  export LOG="${BATS_TEST_TMPDIR}/calls.log"
  mkdir -p "${BATS_TEST_TMPDIR}/bin"

  cat > "${BATS_TEST_TMPDIR}/bin/kubectl" << 'STUB'
#!/usr/bin/env bash
echo "kubectl $*" >> "$LOG"
[[ -n "${KUBECTL_FAIL:-}" ]] && { echo "Unable to connect to the server" >&2; exit 1; }
[[ "$*" == *"get secret tekton-gitops-github-token"* ]] && printf '%s' "$(printf '%s' "$TOKEN" | base64)"
exit 0
STUB

  cat > "${BATS_TEST_TMPDIR}/bin/gh" << 'STUB'
#!/usr/bin/env bash
echo "gh $*" >> "$LOG"
[[ -n "${GH_FAIL:-}" ]] && exit 1
case "$*" in
  *"/hooks"*) printf '%s\n' "${HOOKS:-true}" ;;
  *"/rules/branches/main"*) printf '%s\n' "${REVIEWS:-0}" ;;
  *) echo "unexpected gh call: $*" >&2; exit 1 ;;
esac
STUB

  # The config with the Authorization header arrives on stdin, so the token is never an argument.
  cat > "${BATS_TEST_TMPDIR}/bin/curl" << 'STUB'
#!/usr/bin/env bash
echo "curl $*" >> "$LOG"
case "$*" in
  *ghcr.io/token*) printf '{"token":"ghcr-anon"}'; exit 0 ;;
esac
code=200
case "$*" in
  *"${GITOPS}/pulls"* | *"${GITOPS}/contents"*) code="${GITOPS_CODE:-200}" ;;
  *"${APP}/pulls"* | *"${APP}/contents"*) code="${APP_CODE:-200}" ;;
  *"tags/list"*) code="${TAGS_CODE:-200}" ;;
esac
printf '%s' "$code"
STUB

  chmod +x "${BATS_TEST_TMPDIR}/bin/"*
  export PATH="${BATS_TEST_TMPDIR}/bin:${PATH}"
  export APP GITOPS TOKEN LOG
}

@test "every grant in place: five PASS lines, exit 0, token never leaves stdin" {
  run "$SCRIPT" "$APP" "$GITOPS"
  [ "$status" -eq 0 ]
  grep -qE '^PASS +token-app ' <<< "$output"
  grep -qE '^PASS +token-gitops ' <<< "$output"
  grep -qE '^PASS +image-public ' <<< "$output"
  grep -qE '^PASS +webhook ' <<< "$output"
  grep -qE '^PASS +merge-rules ' <<< "$output"
  [[ "$output" == *"read-only proof"* ]]
  [[ "$output" != *"$TOKEN"* ]]
  ! grep -qF -- "$TOKEN" "$LOG"
}

@test "the gitops repo missing from the PAT: exit 1, named on its own line" {
  GITOPS_CODE=403 run "$SCRIPT" "$APP" "$GITOPS"
  [ "$status" -eq 1 ]
  grep -qE '^PASS +token-app ' <<< "$output"
  grep -qE '^FAIL +token-gitops ' <<< "$output"
  [[ "$output" == *"add $GITOPS to the fine-grained token"* ]]
}

@test "a private ghcr package: exit 1" {
  TAGS_CODE=403 run "$SCRIPT" "$APP" "$GITOPS"
  [ "$status" -eq 1 ]
  grep -qE '^FAIL +image-public ' <<< "$output"
  [[ "$output" == *"Change visibility"* ]]
}

@test "no push webhook: exit 1" {
  HOOKS=false run "$SCRIPT" "$APP" "$GITOPS"
  [ "$status" -eq 1 ]
  grep -qE '^FAIL +webhook ' <<< "$output"
}

@test "unreachable cluster: exit 2, never 1" {
  KUBECTL_FAIL=1 run "$SCRIPT" "$APP" "$GITOPS"
  [ "$status" -eq 2 ]
  grep -qE '^UNKNOWN +token-app ' <<< "$output"
  grep -qE '^UNKNOWN +token-gitops ' <<< "$output"
}
