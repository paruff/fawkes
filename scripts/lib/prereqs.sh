#!/usr/bin/env bash
# =============================================================================
# File: scripts/lib/prereqs.sh

set -euo pipefail
# Purpose: Prerequisite checking and tool installation
# =============================================================================

# Only what a deployment runs. The wider developer toolset is `scripts/tools.sh check`.
check_prereqs() {
  echo "🔎 Validating prerequisites..."
  local script_dir tool tools=(kubectl terraform jq base64 openssl) missing=()
  script_dir="$(dirname "${BASH_SOURCE[0]:-$0}")/.."
  case "${PROVIDER:-}" in
    azure) tools+=(az) ;;
    aws) tools+=(aws) ;;
    gcp) tools+=(gcloud) ;;
  esac
  for tool in "${tools[@]}"; do
    command -v "$tool" > /dev/null 2>&1 || missing+=("$tool")
  done
  if [[ ${#missing[@]} -gt 0 && ("${AUTO_INSTALL:-}" == "1" || "${AUTO_INSTALL:-}" == "true") ]]; then
    echo "AUTO_INSTALL enabled — running installer non-interactively..."
    if [[ "$(uname -s)" == "Darwin" ]]; then
      bash "${script_dir}/brew-install.sh" --yes --accept-driver-permissions
    else
      bash "${script_dir}/tools-install.sh" --yes
    fi
    missing=()
    for tool in "${tools[@]}"; do
      command -v "$tool" > /dev/null 2>&1 || missing+=("$tool")
    done
  fi
  if [[ ${#missing[@]} -gt 0 ]]; then
    error_exit "Missing required tools: ${missing[*]}. Install them (./scripts/tools.sh install) and try again."
  fi
  echo "✅ All required tools are installed."
}
