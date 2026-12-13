#!/usr/bin/env bats
# scripts/validate-plane-cluster.sh (AT-E1-001) against stubbed az and kubectl (#2903):
# it must test the current kube context, never switch it, and skip AKS-only checks off AKS.

bats_require_minimum_version 1.5.0

setup() {
  ROOT="$(cd "${BATS_TEST_DIRNAME}/../../.." && pwd)"
  SCRIPT="$ROOT/scripts/validate-plane-cluster.sh"
  export CALLS="${BATS_TEST_TMPDIR}/calls"
  stub="${BATS_TEST_TMPDIR}/bin"
  mkdir -p "$stub"
  cat > "$stub/az" << 'STUB'
#!/usr/bin/env bash
echo "az $*" >> "$CALLS"
case "$*" in
  *"provisioningState"*) echo Succeeded ;;
  *"powerState"*) echo Running ;;
  *"fqdn"*) echo "aks.example.azmk8s.io" ;;
esac
exit 0
STUB
  cat > "$stub/kubectl" << 'STUB'
#!/usr/bin/env bash
echo "kubectl $*" >> "$CALLS"
case "$*" in
  *"current-context"*) echo "${CTX:-k3s-lan}" ;;
  *"cluster.server"*) echo "${SERVER:-https://lan.example:6443}" ;;
  *"kubernetes.azure.com/cluster"*) [[ -n "${AKS_NODES:-}" ]] && echo "node/aks-1" ;;
esac
exit 0
STUB
  chmod +x "$stub"/*
  export PATH="$stub:$PATH"
  cd "$BATS_TEST_TMPDIR" || return 1 # reports/ land in the temp dir
}

@test "never fetches AKS credentials, on AKS or off it" {
  run "$SCRIPT" -c fawkes-dev-aks -g rg
  AKS_NODES=1 SERVER=https://aks.example.azmk8s.io:443 run "$SCRIPT" -c fawkes-dev-aks -g rg
  run ! grep -q "get-credentials" "$CALLS"
}

@test "off AKS, the Azure-only checks are skipped and az is never called" {
  run "$SCRIPT" -c fawkes-dev-aks -g rg
  [[ "$output" == *"SKIP"*"Cluster Exists"* ]]
  [[ "$output" != *"FAIL"*"Azure"* ]]
  run ! grep -q "^az " "$CALLS"
}

@test "on AKS, a context that points at another cluster fails and names it" {
  AKS_NODES=1 CTX=other SERVER=https://other.example:443 run "$SCRIPT" -c fawkes-dev-aks -g rg
  grep -q "kubectl Configuration: .*other" <<< "$output"
  [[ "$status" -ne 0 ]]
}

@test "on AKS, the current context matching the cluster passes the configuration check" {
  AKS_NODES=1 CTX=fawkes-dev-aks SERVER=https://aks.example.azmk8s.io:443 run "$SCRIPT" -c fawkes-dev-aks -g rg
  grep -q "✓.*kubectl Configuration: .*fawkes-dev-aks" <<< "$output"
}

@test "--platform aks forces the AKS checks even without AKS node labels" {
  run "$SCRIPT" -c fawkes-dev-aks -g rg --platform aks
  grep -q "^az aks show" "$CALLS"
}

@test "make KUBE_CONTEXT=<unknown> stops instead of falling back to the current context" {
  cat > "$stub/kubectl" << 'STUB'
#!/usr/bin/env bash
exit 1
STUB
  run make -s -C "$ROOT" -n validate-plane-gitops KUBE_CONTEXT=no-such-context
  [[ "$status" -ne 0 ]]
  [[ "$output" == *"no-such-context"* ]]
}
