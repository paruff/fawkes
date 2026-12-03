#!/usr/bin/env bash
# Validate a Backstage template run (#2354, #1950): it produced a GitHub repo,
# a catalog entry and a first PipelineRun. Read-only.
# Usage: validate-golden-path-devportal.sh --repo OWNER/NAME [--namespace NS] [--backstage-url URL]
# Backstage rejects anonymous calls (401): export BACKSTAGE_TOKEN for the catalog check.
# Exit: 0=all checks pass, 1=a check failed, 2=bad usage
set -euo pipefail

NAMESPACE="${NAMESPACE:-fawkes}"
BACKSTAGE_URL="${BACKSTAGE_URL:-http://backstage.${NAMESPACE}.svc:7007}"
REPO=""

usage() { echo "Usage: $0 --repo OWNER/NAME [--namespace NS] [--backstage-url URL]"; }

while [ $# -gt 0 ]; do
  case "$1" in
    --repo)
      REPO="${2:-}"
      shift 2
      ;;
    -n | --namespace)
      NAMESPACE="${2:-}"
      shift 2
      ;;
    --backstage-url)
      BACKSTAGE_URL="${2:-}"
      shift 2
      ;;
    -h | --help)
      usage
      exit 0
      ;;
    *)
      usage >&2
      exit 2
      ;;
  esac
done
[[ "$REPO" =~ ^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$ ]] || {
  usage >&2
  exit 2
}
SERVICE="${REPO#*/}"

failed=0
check() { # name, command...
  local name="$1"
  shift
  if "$@" > /dev/null 2>&1; then echo "[PASS] $name"; else
    echo "[FAIL] $name"
    failed=1
  fi
}

pipelinerun_exists() {
  kubectl get pipelinerun -n "$NAMESPACE" -o name | grep -q "$SERVICE"
}

check "GitHub repo $REPO exists" gh api "repos/${REPO}" --jq .full_name
check "catalog-info.yaml in $REPO" gh api "repos/${REPO}/contents/catalog-info.yaml" --jq .path
check "Backstage catalog has component $SERVICE" \
  curl -fsS --max-time 10 -H "Authorization: Bearer ${BACKSTAGE_TOKEN:-}" "${BACKSTAGE_URL}/api/catalog/entities/by-name/component/default/${SERVICE}"
check "PipelineRun for $SERVICE in $NAMESPACE" pipelinerun_exists

exit "$failed"
