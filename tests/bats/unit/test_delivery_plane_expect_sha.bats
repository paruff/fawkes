#!/usr/bin/env bats
# --expect-sha makes the delivery plane (pipeline + gitops planes) check one commit, not whatever
# is latest (#3057, B0a). kubectl and gh are stubbed; the stubs read their data from $WORK.

bats_require_minimum_version 1.5.0

setup() {
  ROOT="$(cd "${BATS_TEST_DIRNAME}/../../.." && pwd)"
  export WORK="${BATS_TEST_TMPDIR}" REPORT_DIR="${BATS_TEST_TMPDIR}/reports"
  mkdir -p "${WORK}/bin"
  cat > "${WORK}/bin/kubectl" << 'STUB'
#!/usr/bin/env bash
case "$*" in
  *"get pipelinerun"*) cat "$WORK/runs.json" ;;
  *"get rollout"*) printf '%s' "ghcr.io/paruff/python-fawkes-path:${LIVE_TAG}" ;;
  *) exit 0 ;;
esac
STUB
  cat > "${WORK}/bin/gh" << 'STUB'
#!/usr/bin/env bash
# The gitops manifest, as the contents API returns it (base64 in .content).
if [[ "$*" == *contents* ]]; then
  printf 'image: ghcr.io/paruff/python-fawkes-path:%s\n' "${GIT_TAG}" | base64
fi
STUB
  chmod +x "${WORK}/bin/kubectl" "${WORK}/bin/gh"
  export PATH="${WORK}/bin:${PATH}"
  # Oldest first, the way `kubectl --sort-by=.metadata.creationTimestamp` returns them.
  jq -n '{items: [
    {metadata:{name:"python-fawkes-path-old"}, status:{conditions:[{type:"Succeeded",status:"True",reason:"Succeeded"}], results:[{name:"image-tag",value:"1111111"}]}},
    {metadata:{name:"python-fawkes-path-new"}, status:{conditions:[{type:"Succeeded",status:"True",reason:"Succeeded"}], results:[{name:"image-tag",value:"2222222"}]}}
  ]}' > "${WORK}/runs.json"
}

pipeline() { # shellcheck disable=SC1091
  source "${ROOT}/scripts/validate-golden-path-pipeline.sh"
}
gitops() { # shellcheck disable=SC1091
  source "${ROOT}/scripts/validate-golden-path-gitops.sh"
}

@test "pipeline: without --expect-sha the latest run is the one checked" {
  pipeline
  check_latest_run > "${WORK}/out"
  [ "$RUN_NAME" = "python-fawkes-path-new" ]
}

@test "pipeline: with an expected SHA, the run that built it is checked even when it is not the latest" {
  pipeline
  EXPECT_SHA=1111111
  check_latest_run > "${WORK}/out"
  [ "$RUN_NAME" = "python-fawkes-path-old" ]
  [ "$RUN_SHA" = "1111111" ]
  [ "$FAILED_TESTS" -eq 0 ]
}

@test "pipeline: a SHA no run built fails and names the latest run and what it built" {
  pipeline
  EXPECT_SHA=9999999
  rc=0
  check_latest_run > "${WORK}/out" || rc=$?
  [ "$rc" -eq 1 ]
  [ "$FAILED_TESTS" -eq 1 ]
  grep -q "9999999" "${WORK}/out"
  grep -q "python-fawkes-path-new" "${WORK}/out"
  grep -q "2222222" "${WORK}/out"
}

@test "gitops: git HEAD and the live image both carry the expected SHA" {
  gitops
  EXPECT_SHA=2222222
  GIT_TAG=2222222 LIVE_TAG=2222222 check_image_matches_git > "${WORK}/out"
  [ "$FAILED_TESTS" -eq 0 ]
}

@test "gitops: git HEAD still has an older tag, so the bump for the SHA never landed" {
  gitops
  EXPECT_SHA=2222222
  GIT_TAG=1111111 LIVE_TAG=1111111 check_image_matches_git > "${WORK}/out"
  [ "$FAILED_TESTS" -ge 1 ]
  grep -q "2222222" "${WORK}/out"
}

@test "gitops: git HEAD has the SHA but Argo CD has not rolled it out" {
  gitops
  EXPECT_SHA=2222222
  GIT_TAG=2222222 LIVE_TAG=1111111 check_image_matches_git > "${WORK}/out"
  [ "$FAILED_TESTS" -ge 1 ]
}

@test "gitops: without --expect-sha a consistent older tag still passes" {
  gitops
  GIT_TAG=1111111 LIVE_TAG=1111111 check_image_matches_git > "${WORK}/out"
  [ "$FAILED_TESTS" -eq 0 ]
}

@test "both planes reject a malformed --expect-sha with exit 2, before touching the cluster" {
  for plane in pipeline gitops; do
    rc=0
    "${ROOT}/scripts/validate-golden-path-${plane}.sh" --expect-sha not-a-sha > "${WORK}/out" 2>&1 || rc=$?
    [ "$rc" -eq 2 ]
  done
}

@test "both planes list --expect-sha in --help" {
  for plane in pipeline gitops; do
    "${ROOT}/scripts/validate-golden-path-${plane}.sh" --help | grep -q -- "--expect-sha"
  done
}
