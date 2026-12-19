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
  # Tests that do not set a list check the no-list behaviour; the repo list has its own test.
  export REQUIRED_APPS_FILE=/nonexistent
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

@test "an Argo CD application is Degraded and there is no required list: exit 1" {
  APPS=$'argocd Healthy\nfawkes-golden-paths Degraded' REQUIRED_APPS_FILE=/nonexistent run "$SCRIPT"
  [ "$status" -eq 1 ]
  [[ "$output" == *"fail"*"fawkes-golden-paths"* ]]
}

@test "a required application is Degraded: exit 1 (#3150)" {
  printf 'argocd\n# comment\ntekton\n' > "${BATS_TEST_TMPDIR}/required.txt"
  APPS=$'argocd Healthy\ntekton Degraded' REQUIRED_APPS_FILE="${BATS_TEST_TMPDIR}/required.txt" run "$SCRIPT"
  [ "$status" -eq 1 ]
  [[ "$output" == *"fail"*"tekton"* ]]
}

@test "only an optional application is Degraded: exit 0, and the warning names it (#3150)" {
  printf 'argocd\n' > "${BATS_TEST_TMPDIR}/required.txt"
  APPS=$'argocd Healthy\nopenbao-secrets Degraded' REQUIRED_APPS_FILE="${BATS_TEST_TMPDIR}/required.txt" run "$SCRIPT"
  [ "$status" -eq 0 ]
  [[ "$output" == *"warn"*"openbao-secrets"*"not required"* ]]
}

@test "a required application is missing from the cluster: exit 1 (#3150)" {
  printf 'argocd\ntekton\n' > "${BATS_TEST_TMPDIR}/required.txt"
  APPS='argocd Healthy' REQUIRED_APPS_FILE="${BATS_TEST_TMPDIR}/required.txt" run "$SCRIPT"
  [ "$status" -eq 1 ]
  [[ "$output" == *"fail"*"tekton"*"not deployed"* ]]
}

@test "the repo's required list names only real platform applications (#3150)" {
  list="${BATS_TEST_DIRNAME}/../../../scripts/lib/lan-required-apps.txt"
  [ -s "$list" ]
  while read -r app; do
    [[ -z "$app" || "$app" == \#* ]] && continue
    grep -rqs --include='*-application.yaml' "name: $app\$" "${BATS_TEST_DIRNAME}/../../../platform" \
      || grep -qs "name: $app\$" "${BATS_TEST_DIRNAME}/../../../platform/bootstrap/networking-application.yaml" \
      || {
        echo "no Application named $app"
        false
      }
  done < "$list"
}

@test "the API times out: exit 2, never 0" {
  KUBECTL_TIMEOUT=1 run "$SCRIPT"
  [ "$status" -eq 2 ]
  [[ "$output" == *"unreachable"* ]]
  [[ "$output" != *"10.0.0.5"* ]]
}
