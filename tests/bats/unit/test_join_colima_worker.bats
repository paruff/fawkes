#!/usr/bin/env bats
# scripts/homelab/join-colima-worker.sh against stubbed colima and launchctl (#2903).

bats_require_minimum_version 1.5.0

setup() {
  ROOT="$(cd "${BATS_TEST_DIRNAME}/../../.." && pwd)"
  SCRIPT="$ROOT/scripts/homelab/join-colima-worker.sh"
  export CALLS="${BATS_TEST_TMPDIR}/calls" STDIN_LOG="${BATS_TEST_TMPDIR}/stdin"
  export LAUNCH_AGENTS_DIR="${BATS_TEST_TMPDIR}/agents"
  stub="${BATS_TEST_TMPDIR}/bin"
  mkdir -p "$stub"
  cat > "$stub/colima" << 'STUB'
#!/usr/bin/env bash
echo "colima $*" >> "$CALLS"
case "$*" in
  *"is-active"*) exit "${AGENT_ACTIVE:-1}" ;;
  *"addr show col0"*) echo "192.0.2.10" ;;
  *"cat > /etc/rancher/k3s/agent-token"*) cat >> "$STDIN_LOG" ;;
esac
exit 0
STUB
  cat > "$stub/launchctl" << 'STUB'
#!/usr/bin/env bash
echo "launchctl $*" >> "$CALLS"
STUB
  chmod +x "$stub"/*
  export PATH="$stub:$PATH"
  export K3S_URL="https://192.0.2.1:6443" K3S_TOKEN="s3cret-token" K3S_VERSION="v1.37.2+k3s1" # pragma: allowlist secret (test fixture)
}

@test "fails without K3S_URL, K3S_TOKEN or K3S_VERSION and never calls colima" {
  for v in K3S_URL K3S_TOKEN K3S_VERSION; do
    run -1 env -u "$v" "$SCRIPT"
    [[ "$output" == *"$v"* ]]
  done
  [[ ! -f "$CALLS" ]]
}

@test "starts a bridged containerd profile with the requested size" {
  run -0 env PROFILE=mbp13 CPUS=6 MEMORY=12 "$SCRIPT"
  grep -q "colima start -p mbp13 --cpu 6 --memory 12 --runtime containerd --network-address" "$CALLS"
}

@test "joins as a worker on col0, at the pinned version, without a taint by default" {
  run -0 "$SCRIPT"
  grep -q "INSTALL_K3S_VERSION=v1.37.2+k3s1" "$CALLS"
  grep -q "agent --node-ip 192.0.2.10 --flannel-iface col0 --node-label fawkes.io/role=worker" "$CALLS"
  run ! grep -q "node-taint" "$CALLS"
}

@test "INTERMITTENT=true adds the intermittent taint" {
  run -0 env INTERMITTENT=true "$SCRIPT"
  grep -q -- "--node-taint fawkes.io/intermittent=true:NoSchedule" "$CALLS"
}

@test "the token goes over stdin, never into argv or output" {
  run -0 "$SCRIPT"
  [[ "$output" != *"s3cret-token"* ]]
  [[ "$(cat "$STDIN_LOG")" == "s3cret-token" ]]
  run ! grep -q "s3cret-token" "$CALLS"
}

@test "an agent that is already running is not reinstalled" {
  run -0 env AGENT_ACTIVE=0 "$SCRIPT"
  run ! grep -q "get.k3s.io" "$CALLS"
  [[ ! -f "$STDIN_LOG" ]]
}

@test "installs a login item for the profile unless AUTOSTART=false" {
  run -0 env PROFILE=mbp13 "$SCRIPT"
  grep -q "<string>mbp13</string>" "$LAUNCH_AGENTS_DIR/dev.fawkes.colima-mbp13.plist"
  grep -q "launchctl bootstrap" "$CALLS"
  rm -rf "$LAUNCH_AGENTS_DIR" "$CALLS"
  run -0 env PROFILE=mbp13 AUTOSTART=false "$SCRIPT"
  [[ ! -d "$LAUNCH_AGENTS_DIR" ]]
}
