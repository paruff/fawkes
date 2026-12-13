#!/usr/bin/env bats
# scripts/check-lan-cluster.sh: k3s-lan healthy (0), degraded (1) or unreachable (2) (#2955).
# kubectl is stubbed; no cluster is reached and no address or kubeconfig is printed.

bats_require_minimum_version 1.5.0

setup() {
  SCRIPT="${BATS_TEST_DIRNAME}/../../../scripts/check-lan-cluster.sh"
  export LOG="${BATS_TEST_TMPDIR}/kubectl.log"
  mkdir -p "${BATS_TEST_TMPDIR}/bin"

  cat > "${BATS_TEST_TMPDIR}/bin/kubectl" << 'STUB'
#!/usr/bin/env bash
echo "kubectl $*" >> "$LOG"
[[ -n "${KUBECTL_TIMEOUT:-}" ]] && { echo "Unable to connect to the server: dial tcp 10.0.0.5:6443: i/o timeout" >&2; exit 1; }
args="$*"
case "$args" in
  *"/readyz"*) echo "ok" ;;
  *" get nodes --no-headers"*) printf '%s\n' "${NODES:-nuc Ready <none> 10d v1.31.1}" ;;
  *" get node "*)
    name=$(sed -E 's/.* get node ([^ ]+).*/\1/' <<< "$args")
    [[ " ${TAINTED:-} " == *" $name "* ]] && echo "fawkes.io/intermittent"
    ;;
  *" get applications"*) printf '%s\n' "${APPS:-argocd Healthy}" ;;
  *) echo "unexpected kubectl call: $*" >&2; exit 1 ;;
esac
exit 0
STUB
  chmod +x "${BATS_TEST_TMPDIR}/bin/kubectl"
  export PATH="${BATS_TEST_TMPDIR}/bin:${PATH}"
  export LOG
}

@test "every node ready and every app healthy: exit 0" {
  run "$SCRIPT"
  [ "$status" -eq 0 ]
  [[ "$output" == *"healthy"* ]]
  [[ "$output" != *"fail"* ]]
}

@test "an always-on node is NotReady: exit 1" {
  NODES=$'nuc Ready <none> 10d v1.31.1\nnas NotReady <none> 10d v1.31.1' run "$SCRIPT"
  [ "$status" -eq 1 ]
  [[ "$output" == *"fail"*"nas"* ]]
}

@test "only an intermittent node is NotReady: exit 0 with a warning" {
  NODES=$'nuc Ready <none> 10d v1.31.1\nmac NotReady <none> 10d v1.31.1' \
    TAINTED="mac" run "$SCRIPT"
  [ "$status" -eq 0 ]
  [[ "$output" == *"warn"*"mac"* ]]
}

@test "an Argo CD application is Degraded: exit 1" {
  APPS=$'argocd Healthy\nfawkes-golden-paths Degraded' run "$SCRIPT"
  [ "$status" -eq 1 ]
  [[ "$output" == *"fail"*"fawkes-golden-paths"* ]]
}

@test "the API times out: exit 2, never 0" {
  KUBECTL_TIMEOUT=1 run "$SCRIPT"
  [ "$status" -eq 2 ]
  [[ "$output" == *"unreachable"* ]]
  [[ "$output" != *"10.0.0.5"* ]]
}
