#!/usr/bin/env bash
# Put a secret into OpenBao by hand, for values no script can generate (tokens, keys).
# External Secrets copies it into the Kubernetes Secret of the same name within the
# hour (platform/apps/openbao-secrets/externalsecrets.yaml). Replaces what is stored.
#
# Usage: put-secret.sh <namespace> <name> <key>=<value> | <key>=@<file> | <key>=- ...
#   key=-       reads the value from stdin, so it stays out of shell history
#   key=@file   reads the value from a file
# Example: put-secret.sh fawkes sonarqube-scan-token token=-
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/lib/openbao.sh"

if [[ $# -lt 3 ]]; then
  sed -n 's/^# \{0,1\}//p' "$0" | sed -n '/^Usage/,/^Example/p' >&2
  exit 2
fi
path="$1/$2"
shift 2

json='{}'
for pair in "$@"; do
  key="${pair%%=*}" value="${pair#*=}"
  case "$value" in
    -) value="$(cat)" ;;
    @*) value="$(cat "${value#@}")" ;;
  esac
  json="$(jq -c --arg k "$key" --arg v "$value" '.[$k] = $v' <<< "$json")"
done

wait_for_openbao 60s
bao_put "$path" "$json"
echo "stored  $path (keys: $(jq -r 'keys | join(", ")' <<< "$json"))"
