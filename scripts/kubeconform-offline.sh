#!/usr/bin/env bash
# scripts/kubeconform-offline.sh — validate Kubernetes manifests with kubeconform from a local
# schema cache, so the kubeval pre-push hook runs with the network off once the cache is filled (#2762).
#
# Schemas are for the cluster's pinned Kubernetes version (infra/azure/variables.tf). A schema the
# manifests need and the cache lacks is downloaded once from yannh/kubernetes-json-schema; a kind
# with no published schema (a CRD) is recorded as <file>.missing, so offline runs skip it as before
# (-ignore-missing-schemas). The cache lives outside the repo, keyed by version:
#   ${FAWKES_SCHEMA_CACHE:-${XDG_CACHE_HOME:-$HOME/.cache}/fawkes/kubeconform-schemas}/v<version>-standalone-strict/
#
# Usage: scripts/kubeconform-offline.sh FILE...
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SOURCE="https://raw.githubusercontent.com/yannh/kubernetes-json-schema/master"

die() {
  echo "kubeconform-offline: $*" >&2
  exit 2
}

[ "$#" -gt 0 ] || die "usage: $0 FILE..."
for tool in kubeconform jq curl; do
  command -v "$tool" > /dev/null || die "$tool is not installed"
done

version="$(sed -n '/variable "kubernetes_version"/,/^}/s/.*default *= *"\([0-9.]*\)".*/\1/p' \
  "$ROOT/infra/azure/variables.tf")"
[ -n "$version" ] || die "no kubernetes_version default in infra/azure/variables.tf"

cache="${FAWKES_SCHEMA_CACHE:-${XDG_CACHE_HOME:-$HOME/.cache}/fawkes/kubeconform-schemas}"
dir="$cache/v${version}-standalone-strict"
mkdir -p "$dir"
template="$dir/{{.ResourceKind}}{{.KindSuffix}}.json"

# The schema file each resource needs, in kubeconform's own naming: configmap-v1.json,
# deployment-apps-v1.json, ingress-networking-v1.json (the API group's first label).
needed="$(kubeconform -ignore-missing-schemas -output json -verbose -schema-location "$template" "$@" \
  | jq -r '.resources[] | select(.kind != "") | .version as $v
    | (.kind | ascii_downcase) + "-"
    + (if ($v | contains("/")) then ($v | split("/") | (.[0] | split(".")[0] | ascii_downcase) + "-" + .[1]) else $v end)
    + ".json"' | sort -u)" || true

for file in $needed; do
  [ -f "$dir/$file" ] || [ -f "$dir/$file.missing" ] && continue
  code="$(curl -sS -o "$dir/$file.part" -w '%{http_code}' "$SOURCE/v${version}-standalone-strict/$file")" || {
    rm -f "$dir/$file.part"
    die "cannot download $file into $dir; run once with the network on to fill the cache"
  }
  case "$code" in
    200) mv "$dir/$file.part" "$dir/$file" ;;
    404) rm -f "$dir/$file.part" && : > "$dir/$file.missing" ;;
    *)
      rm -f "$dir/$file.part"
      die "downloading $file returned HTTP $code"
      ;;
  esac
done

exec kubeconform -strict -ignore-missing-schemas -schema-location "$template" "$@"
