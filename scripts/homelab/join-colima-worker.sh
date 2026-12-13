#!/usr/bin/env bash
# =============================================================================
# File: scripts/homelab/join-colima-worker.sh
# Purpose: Join a Mac (Intel or Apple Silicon) to the k3s-lan cluster as a
#          worker: a colima VM on bridged networking runs a k3s agent (#2903).
#
# Colima's own `kubernetes.enabled` stays off: it would start a separate
# single-node k3s server, not join this cluster.
#
# Usage (run on the Mac that becomes the node):
#   K3S_URL=https://<server>:6443 K3S_TOKEN=<token> K3S_VERSION=<server version> \
#     PROFILE=lan CPUS=8 MEMORY=10 ./join-colima-worker.sh
#
# K3S_VERSION must match the server (`kubectl get nodes` shows it).
# INTERMITTENT=true taints the node for machines that power down; workloads
# then need a toleration. AUTOSTART=false skips the login item.
# =============================================================================
set -euo pipefail

for v in K3S_URL K3S_TOKEN K3S_VERSION; do
  [[ -n "${!v:-}" ]] || {
    echo "ERROR: $v is required (see the usage in $0)" >&2
    exit 1
  }
done

PROFILE="${PROFILE:-lan}"
CPUS="${CPUS:-4}"
MEMORY="${MEMORY:-6}"
TOKEN_FILE=/etc/rancher/k3s/agent-token
LAUNCH_AGENTS_DIR="${LAUNCH_AGENTS_DIR:-$HOME/Library/LaunchAgents}"

vm() { colima ssh -p "$PROFILE" -- "$@"; }

echo "== colima profile ${PROFILE} (${CPUS} CPU, ${MEMORY} GiB, bridged) =="
colima start -p "$PROFILE" --cpu "$CPUS" --memory "$MEMORY" --runtime containerd --network-address

if vm systemctl is-active --quiet k3s-agent; then
  echo "k3s agent already running in ${PROFILE}; not reinstalling."
else
  node_ip="$(vm sh -c "ip -4 -o addr show col0 | awk '{print \$4}' | cut -d/ -f1")"
  [[ -n "$node_ip" ]] || {
    echo "ERROR: no address on col0; is the profile on bridged networking?" >&2
    exit 1
  }
  agent_args="agent --node-ip ${node_ip} --flannel-iface col0 --node-label fawkes.io/role=worker"
  [[ "${INTERMITTENT:-false}" == "true" ]] && agent_args+=" --node-taint fawkes.io/intermittent=true:NoSchedule"

  # The token travels over stdin into a root-only file, never through argv.
  printf '%s' "$K3S_TOKEN" | vm sudo sh -c "install -d -m 700 /etc/rancher/k3s && umask 077 && cat > ${TOKEN_FILE}"
  echo "== k3s agent ${K3S_VERSION} -> ${K3S_URL} =="
  vm sudo env INSTALL_K3S_VERSION="$K3S_VERSION" K3S_URL="$K3S_URL" K3S_TOKEN_FILE="$TOKEN_FILE" \
    sh -c "curl -sfL https://get.k3s.io | sh -s - ${agent_args}"
fi

if [[ "${AUTOSTART:-true}" != "false" ]]; then
  label="dev.fawkes.colima-${PROFILE}"
  plist="${LAUNCH_AGENTS_DIR}/${label}.plist"
  colima_bin="$(command -v colima)" # launchd needs an absolute path
  mkdir -p "$LAUNCH_AGENTS_DIR"
  cat > "$plist" << EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
	<key>Label</key>
	<string>${label}</string>
	<key>EnvironmentVariables</key>
	<dict>
		<key>PATH</key>
		<string>$(dirname "$colima_bin"):/usr/bin:/bin:/usr/sbin:/sbin</string>
	</dict>
	<key>ProgramArguments</key>
	<array>
		<string>${colima_bin}</string>
		<string>start</string>
		<string>-p</string>
		<string>${PROFILE}</string>
	</array>
	<key>RunAtLoad</key>
	<true/>
</dict>
</plist>
EOF
  # bootout first so a re-run replaces an already-loaded item
  launchctl bootout "gui/$(id -u)/${label}" 2> /dev/null || true
  launchctl bootstrap "gui/$(id -u)" "$plist"
  echo "Login item ${label} installed: colima profile ${PROFILE} starts at login."
fi

echo "Done. Check: kubectl --context k3s-lan get nodes"
