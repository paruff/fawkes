#!/usr/bin/env bats
# --expect-sha in the security and DORA planes (#3057, B0a). The security plane must verify the
# signature of the canary's image, not of whatever is live; the DORA plane must find the deployment
# event the pipeline records for that commit. kubectl, gh and cosign are stubbed.

bats_require_minimum_version 1.5.0

setup() {
  ROOT="$(cd "${BATS_TEST_DIRNAME}/../../.." && pwd)"
  export WORK="${BATS_TEST_TMPDIR}" REPORT_DIR="${BATS_TEST_TMPDIR}/reports"
  mkdir -p "${WORK}/bin"
  cat > "${WORK}/bin/kubectl" << 'STUB'
#!/usr/bin/env bash
case "$*" in
  *"get rollout"*) printf '%s' "ghcr.io/paruff/python-fawkes-path:${LIVE_TAG}" ;;
  *) exit 0 ;;
esac
STUB
  cat > "${WORK}/bin/cosign" << 'STUB'
#!/usr/bin/env bash
echo "cosign $*" >> "$WORK/cosign.calls"
exit 0
STUB
  # Deployments for a ref, then the statuses of one deployment (newest first), as the REST API returns them.
  cat > "${WORK}/bin/gh" << 'STUB'
#!/usr/bin/env bash
case "$*" in
  *"/deployments?ref="*) cat "$WORK/deployments.json" ;;
  *"/statuses"*)
    id=$(sed -E 's#.*/deployments/([0-9]+)/statuses.*#\1#' <<< "$*")
    cat "$WORK/statuses-$id.json" ;;
  *) exit 0 ;;
esac
STUB
  chmod +x "${WORK}/bin/kubectl" "${WORK}/bin/cosign" "${WORK}/bin/gh"
  export PATH="${WORK}/bin:${PATH}"
}

security() { # shellcheck disable=SC1091
  source "${ROOT}/scripts/validate-golden-path-security.sh"
}
dora() { # shellcheck disable=SC1091
  source "${ROOT}/scripts/validate-golden-path-dora.sh"
}

@test "security: the live image is the expected commit, so its signature is verified" {
  security
  EXPECT_SHA=2222222
  export LIVE_TAG=2222222
  check_live_image_signature > "${WORK}/out"
  [ "$FAILED_TESTS" -eq 0 ]
  grep -q "cosign verify" "${WORK}/cosign.calls"
}

@test "security: a live image from another commit fails and nothing is verified" {
  security
  EXPECT_SHA=2222222
  export LIVE_TAG=1111111
  check_live_image_signature > "${WORK}/out"
  [ "$FAILED_TESTS" -eq 1 ]
  grep -q "1111111" "${WORK}/out"
  grep -q "2222222" "${WORK}/out"
  [ ! -e "${WORK}/cosign.calls" ]
}

@test "security: without --expect-sha any live image is still verified" {
  security
  export LIVE_TAG=1111111
  check_live_image_signature > "${WORK}/out"
  [ "$FAILED_TESTS" -eq 0 ]
  [ -e "${WORK}/cosign.calls" ]
}

@test "dora: a successful deployment for the commit passes, whatever its environment" {
  dora
  EXPECT_SHA=2222222
  echo '[{"id":7,"ref":"2222222","environment":"canary"}]' > "${WORK}/deployments.json"
  echo '[{"state":"success"},{"state":"in_progress"}]' > "${WORK}/statuses-7.json"
  check_deployment_event > "${WORK}/out"
  [ "$FAILED_TESTS" -eq 0 ]
}

@test "dora: no deployment for the commit fails" {
  dora
  EXPECT_SHA=2222222
  echo '[]' > "${WORK}/deployments.json"
  check_deployment_event > "${WORK}/out" || true
  [ "$FAILED_TESTS" -eq 1 ]
  grep -q "2222222" "${WORK}/out"
}

@test "dora: a deployment whose newest status is a failure fails" {
  dora
  EXPECT_SHA=2222222
  echo '[{"id":7,"ref":"2222222","environment":"production"}]' > "${WORK}/deployments.json"
  echo '[{"state":"failure"},{"state":"success"}]' > "${WORK}/statuses-7.json"
  check_deployment_event > "${WORK}/out" || true
  [ "$FAILED_TESTS" -eq 1 ]
}

@test "dora: the API refusing the request fails with the reason" {
  dora
  EXPECT_SHA=2222222
  echo '{"message":"Not Found"}' > "${WORK}/deployments.json"
  check_deployment_event > "${WORK}/out" || true
  [ "$FAILED_TESTS" -eq 1 ]
  grep -q "Not Found" "${WORK}/out"
}

@test "dora: without --expect-sha the deployment check is skipped" {
  dora
  check_deployment_event > "${WORK}/out"
  [ "$TOTAL_TESTS" -eq 0 ]
}

@test "both planes reject a malformed --expect-sha with exit 2, and list the option in --help" {
  for plane in security dora; do
    rc=0
    "${ROOT}/scripts/validate-golden-path-${plane}.sh" --expect-sha not-a-sha > "${WORK}/out" 2>&1 || rc=$?
    [ "$rc" -eq 2 ]
    "${ROOT}/scripts/validate-golden-path-${plane}.sh" --help | grep -q -- "--expect-sha"
  done
}
