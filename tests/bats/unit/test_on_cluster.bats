#!/usr/bin/env bats
# scripts/on-cluster.sh: run a command against exactly one cluster, through an isolated kubeconfig,
# and refuse to run if that cluster cannot be pinned (an empty KUBECONFIG once fell back to AKS).
# kubectl is stubbed; no cluster is reached.

bats_require_minimum_version 1.5.0

setup() {
  SCRIPT="${BATS_TEST_DIRNAME}/../../../scripts/on-cluster.sh"
  mkdir -p "${BATS_TEST_TMPDIR}/bin"
  cat > "${BATS_TEST_TMPDIR}/bin/kubectl" << 'STUB'
#!/usr/bin/env bash
args="$*"
case "$args" in
  "config get-contexts -o name") printf '%b\n' "${CONTEXTS:-fawkes-dev-aks\nk3s-lan}" ;;
  *"config view --minify --flatten --context "*)
    [[ -n "${EMPTY_VIEW:-}" ]] && exit 0
    ctx="${args##* }"; printf 'current-context: %s\n' "${VIEW_CONTEXT:-$ctx}" ;;
  *"config current-context"*) sed -n 's/^current-context: //p' "${KUBECONFIG:-/dev/null}" ;;
  *"config set-context --current --namespace="*) echo "$args" >> "$LOG" ;;
  *) echo "unexpected kubectl call: $args" >&2; exit 1 ;;
esac
STUB
  chmod +x "${BATS_TEST_TMPDIR}/bin/kubectl"
  export PATH="${BATS_TEST_TMPDIR}/bin:${PATH}" LOG="${BATS_TEST_TMPDIR}/calls.log" TMPDIR="${BATS_TEST_TMPDIR}"
}

@test "runs the command with KUBECONFIG pointing at the chosen cluster only" {
  run --separate-stderr "$SCRIPT" lan -- bash -c 'echo "$ON_CLUSTER $(sed -n "s/^current-context: //p" "$KUBECONFIG")"'
  [ "$status" -eq 0 ]
  [ "$output" = "lan k3s-lan" ]
}

@test "aks maps to the AKS context, and AKS_CONTEXT overrides it" {
  run --separate-stderr env AKS_CONTEXT=other CONTEXTS=other "$SCRIPT" aks -- bash -c 'sed -n "s/^current-context: //p" "$KUBECONFIG"'
  [ "$status" -eq 0 ]
  [ "$output" = "other" ]
}

@test "an unknown cluster name is a usage error" {
  run "$SCRIPT" prod -- true
  [ "$status" -eq 64 ]
}

@test "a missing -- or command is a usage error" {
  run "$SCRIPT" lan true
  [ "$status" -eq 64 ]
  run "$SCRIPT" lan --
  [ "$status" -eq 64 ]
}

@test "a context that is not in the kubeconfig refuses to run, never falls back" {
  run env CONTEXTS=fawkes-dev-aks "$SCRIPT" lan -- touch "${BATS_TEST_TMPDIR}/ran"
  [ "$status" -eq 1 ]
  [[ "$output" == *"k3s-lan"* ]]
  [ ! -e "${BATS_TEST_TMPDIR}/ran" ]
}

@test "an empty kubeconfig extract refuses to run" {
  run env EMPTY_VIEW=1 "$SCRIPT" lan -- touch "${BATS_TEST_TMPDIR}/ran"
  [ "$status" -eq 1 ]
  [ ! -e "${BATS_TEST_TMPDIR}/ran" ]
}

@test "an extract whose current context is another cluster refuses to run" {
  run env VIEW_CONTEXT=fawkes-dev-aks "$SCRIPT" lan -- touch "${BATS_TEST_TMPDIR}/ran"
  [ "$status" -eq 1 ]
  [ ! -e "${BATS_TEST_TMPDIR}/ran" ]
}

@test "--namespace sets the default namespace in the isolated copy (argocd --core reads it)" {
  run "$SCRIPT" lan --namespace argocd -- true
  [ "$status" -eq 0 ]
  grep -q 'namespace=argocd' "$LOG"
}

@test "the isolated kubeconfig is private, removed afterwards, and the exit code passes through" {
  run --separate-stderr "$SCRIPT" lan -- bash -c 'stat -c %a "$KUBECONFIG" 2>/dev/null || stat -f %Lp "$KUBECONFIG"; echo "$KUBECONFIG" > "$TMPDIR/kc"; exit 7'
  [ "$status" -eq 7 ]
  [ "${lines[0]}" = "600" ]
  [ ! -e "$(cat "${BATS_TEST_TMPDIR}/kc")" ]
}
