#!/usr/bin/env bash
# List every image running in a cluster and its open HIGH or CRITICAL findings (#3054, AC-BETA-06).
#
# Usage: scripts/aks-image-findings.sh [--context <kube-context>]
#   --context   kube context to read (default: fawkes-dev-aks)
#
# Reads pods only; changes nothing. Needs kubectl, trivy and jq on PATH.
# Exit codes: 0 no finding in any image, 1 findings, 2 an image could not be scanned
# (an image that cannot be scanned is never a pass).
# Images are read from their registry (--image-src remote): no Docker daemon needed, same answer anywhere.
# TRIVY_PLATFORM sets the image platform to scan (default linux/amd64, what AKS nodes run).
set -euo pipefail

context="fawkes-dev-aks"
while [ $# -gt 0 ]; do
  case "$1" in
    --context)
      context="${2:?--context needs a value}"
      shift 2
      ;;
    *)
      echo "unknown argument: $1" >&2
      exit 2
      ;;
  esac
done

for tool in kubectl trivy jq; do
  command -v "$tool" > /dev/null || {
    echo "missing tool: $tool" >&2
    exit 2
  }
done

platform="${TRIVY_PLATFORM:-linux/amd64}"
list='{range .items[*]}{range .spec.initContainers[*]}{.image}{"\n"}{end}{range .spec.containers[*]}{.image}{"\n"}{end}{end}'

images=$(kubectl --context "$context" get pods -A -o jsonpath="$list" | sort -u | sed '/^$/d')
[ -n "$images" ] || {
  echo "no images found in context $context" >&2
  exit 2
}

findings=0
errors=0
count=0
while IFS= read -r image; do
  count=$((count + 1))
  if ! report=$(trivy image --quiet --image-src remote --platform "$platform" --severity HIGH,CRITICAL --format json "$image" 2>&1); then
    echo "cannot scan $image: $report" >&2
    errors=$((errors + 1))
    continue
  fi
  lines=$(printf '%s' "$report" | jq -r --arg image "$image" \
    '.Results[]? | .Vulnerabilities[]? | [$image, .VulnerabilityID, .Severity, .PkgName] | @tsv')
  if [ -n "$lines" ]; then
    printf '%s\n' "$lines"
    findings=$((findings + $(printf '%s\n' "$lines" | wc -l)))
  fi
done <<< "$images"

echo "scanned $count images in $context: $findings high or critical findings, $errors not scanned"
[ "$errors" -eq 0 ] || exit 2
[ "$findings" -eq 0 ] || exit 1
