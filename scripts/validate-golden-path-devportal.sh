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

# The scaffolded trigger names every run scaffolded-fawkes-path-<id>, so match the run's app-repo param, exactly.
pipelinerun_exists() {
  kubectl get pipelinerun -n "$NAMESPACE" \
    -o jsonpath='{range .items[*]}{range .spec.params[*]}{.name}={.value}{"\n"}{end}{end}' \
    | grep -xF "app-repo=$REPO" > /dev/null # no -q: an early exit would SIGPIPE kubectl and pipefail would fail the check
}

check "GitHub repo $REPO exists" gh api "repos/${REPO}" --jq .full_name
check "catalog-info.yaml in $REPO" gh api "repos/${REPO}/contents/catalog-info.yaml" --jq .path
# The component's catalog name is the one in the repo's catalog-info.yaml; it need not be the repo name.
catalog_name() {
  gh api "repos/${REPO}/contents/catalog-info.yaml" --jq .content | base64 --decode \
    | awk '/^metadata:/ {m = 1; next} m && /^[[:space:]]+name:/ {print $2; exit}'
}
CATALOG_NAME=$(catalog_name || true)
if [ -z "$CATALOG_NAME" ]; then
  echo "warning: no metadata.name in $REPO catalog-info.yaml; looking up the repo name $SERVICE" >&2
  CATALOG_NAME="$SERVICE"
fi

check "Backstage catalog has component $CATALOG_NAME" \
  curl -fsS --max-time 10 -H "Authorization: Bearer ${BACKSTAGE_TOKEN:-}" "${BACKSTAGE_URL}/api/catalog/entities/by-name/component/default/${CATALOG_NAME}"
check "PipelineRun for $SERVICE in $NAMESPACE" pipelinerun_exists

exit "$failed"
