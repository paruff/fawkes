#!/usr/bin/env bats
# scripts/session.sh against stubbed az, ssh and ignite.sh: nothing real is touched.

bats_require_minimum_version 1.5.0

setup() {
  ROOT="$(cd "${BATS_TEST_DIRNAME}/../../.." && pwd)"
  export LOG="${BATS_TEST_TMPDIR}/calls"
  : > "$LOG"
  stub="${BATS_TEST_TMPDIR}/bin"
  mkdir -p "$stub"
  cat > "$stub/az" << 'STUB'
#!/usr/bin/env bash
echo "az $*" >> "$LOG"
if [[ "$1 $2" == "aks list" ]]; then
  [[ -z "${AZ_FAIL:-}" ]] || exit 1
  echo "${POWER:-}"
fi
STUB
  cat > "$stub/ssh" << 'STUB'
#!/usr/bin/env bash
echo "ssh $*" >> "$LOG"
[[ -z "${NUC_OFF:-}" ]]
STUB
  cat > "$stub/ignite" << 'STUB'
#!/usr/bin/env bash
echo "ignite $*" >> "$LOG"
STUB
  cat > "$stub/kubectl" << 'STUB'
#!/usr/bin/env bash
echo "kubectl $*" >> "$LOG"
# Failing contexts (space separated) are unreachable.
for c in ${KUBE_DOWN:-}; do [[ "$*" != *"--context $c "* ]] || exit 1; done
case "$*" in
  *"get nodes"*) echo "node1 Ready control-plane" ;;
  *"get namespace argocd"*) [[ -z "${NO_ARGOCD:-}" ]] || exit 1 ;;
  *"get applications"*) echo "${APPS:-app1 Synced Healthy}" ;;
esac
STUB
  mkdir -p "$stub/planes"
  # shellcheck disable=SC2016
  printf '#!/usr/bin/env bash\necho "plane ok" >> "$LOG"\n' > "$stub/planes/validate-golden-path-ok.sh"
  printf '#!/usr/bin/env bash\necho "plane bad" >> "$LOG"\nexit 1\n' > "$stub/planes/validate-golden-path-bad.sh"
  chmod +x "$stub"/* "$stub"/planes/*
  export PATH="$stub:$PATH" IGNITE="$stub/ignite"
  # Verification is off unless a test turns it on, and then runs only stubs.
  export SESSION_VERIFY=0 FAWKES_REPO_UNIT=true FAWKES_REPO_RENDER=true
  export FAWKES_PLANES_DIR="$stub/planes-none" FAWKES_LAN_CONTEXTS="nuc k3s-lan"
}

session() { run bash "$ROOT/scripts/session.sh" "$@"; }
called() { grep -q -- "$1" "$LOG"; }

@test "start: a stopped cluster is started, not rebuilt" {
  POWER=Stopped session start
  [ "$status" -eq 0 ]
  called "az aks start"
  called "az aks get-credentials"
  run ! called "^ignite"
}

@test "start: a running cluster is left alone" {
  POWER=Running session start
  [ "$status" -eq 0 ]
  run ! called "az aks start"
  run ! called "^ignite"
}

@test "start: no cluster runs ignite" {
  session start
  [ "$status" -eq 0 ]
  called "ignite --provider azure dev"
}

@test "start: an az error never runs ignite" {
  AZ_FAIL=1 session start
  [ "$status" -ne 0 ]
  run ! called "^ignite"
}

@test "stop: stops the cluster and powers off the NUC" {
  POWER=Running session stop
  [ "$status" -eq 0 ]
  called "az aks stop"
  called "sudo -n shutdown -h now"
  run ! called "delete\|destroy"
}

@test "stop: the NUC is still powered off when Azure fails, and the exit code says so" {
  AZ_FAIL=1 session stop
  [ "$status" -ne 0 ]
  called "sudo -n shutdown -h now"
}

@test "stop: an unreachable NUC is reported, not claimed off" {
  POWER=Stopped NUC_OFF=1 session stop
  [ "$status" -ne 0 ]
  [[ "$output" == *"not reachable"* ]]
}

@test "an unknown command does nothing" {
  session restart
  [ "$status" -eq 2 ]
  [ ! -s "$LOG" ]
}

# --- verification: repo, Azure and LAN ---------------------------------------

verify() { SESSION_VERIFY=1 POWER=Running session "$@"; }

@test "verify: everything passing exits 0 and says so" {
  verify verify
  [ "$status" -eq 0 ]
  [[ "$output" == *"0 failed"* ]]
  called "--context fawkes-dev-aks get nodes"
  called "--context nuc get nodes"
  called "--context k3s-lan get nodes"
}

@test "verify: a failing repo check fails the run and is named" {
  FAWKES_REPO_UNIT=false verify verify
  [ "$status" -ne 0 ]
  [[ "$output" == *"FAIL"*"repo: unit"* ]]
}

@test "verify: an unreachable LAN cluster is a FAIL, and the others still run" {
  KUBE_DOWN=nuc verify verify
  [ "$status" -ne 0 ]
  [[ "$output" == *"FAIL"*"nuc"*"unreachable"* ]]
  called "--context k3s-lan get nodes"
}

@test "verify: an application that is not Synced and Healthy fails the cluster" {
  APPS="app1 OutOfSync Healthy" verify verify
  [ "$status" -ne 0 ]
  [[ "$output" == *"not Synced and Healthy"* ]]
}

@test "verify: a cluster without Argo CD is skipped, not failed" {
  NO_ARGOCD=1 verify verify
  [ "$status" -eq 0 ]
  [[ "$output" == *"SKIP"*"argocd"* ]]
}

@test "verify: plane scripts run against AKS and a failing plane is reported" {
  FAWKES_PLANES_DIR="$stub/planes" verify verify
  [ "$status" -ne 0 ]
  called "plane ok"
  called "plane bad"
  [[ "$output" == *"FAIL"*"validate-golden-path-bad"* ]]
}

@test "verify: SESSION_VERIFY=0 skips everything" {
  SESSION_VERIFY=0 session verify
  [ "$status" -eq 0 ]
  run ! called "get nodes"
}

@test "start: verifies after the cluster is up" {
  SESSION_VERIFY=1 POWER=Stopped session start
  [ "$status" -eq 0 ]
  [[ "$output" == *"0 failed"* ]]
  called "az aks start"
  called "get nodes"
}

@test "stop: verifies before anything is shut down" {
  SESSION_VERIFY=1 POWER=Running session stop
  [ "$status" -eq 0 ]
  first_nodes="$(grep -n 'get nodes' "$LOG" | head -1 | cut -d: -f1)"
  stop_line="$(grep -n 'az aks stop' "$LOG" | head -1 | cut -d: -f1)"
  off_line="$(grep -n 'shutdown -h now' "$LOG" | head -1 | cut -d: -f1)"
  [ "$first_nodes" -lt "$stop_line" ]
  [ "$first_nodes" -lt "$off_line" ]
}

@test "stop: failed verification never blocks shutdown, and the exit code says so" {
  SESSION_VERIFY=1 POWER=Running FAWKES_REPO_UNIT=false session stop
  [ "$status" -ne 0 ]
  called "az aks stop"
  called "shutdown -h now"
}
