#!/usr/bin/env bash
# =============================================================================
# Script: validate-plane-registry.sh   (AT-E1-009, container registry plane)
# Purpose: Provider-agnostic registry check using only the OCI/Docker Registry
#          v2 API plus docker push/pull: Harbor, GHCR, ECR, ACR, GCR/GAR,
#          GitLab, Docker Hub or any generic registry.
# Usage:   REGISTRY=ghcr.io/paruff ./scripts/validate-plane-registry.sh
#          Creds: REGISTRY_USERNAME + REGISTRY_PASSWORD, or the provider CLI
#          (aws / az / gcloud) when logged in. Harbor extras run only when the
#          provider is harbor (validate-plane-registry-harbor.sh).
# Exit:    0 all checks passed, 1 a check failed (no check is ever skipped
#          silently: missing credentials FAIL the login check).
# =============================================================================
set -euo pipefail

REGISTRY="${REGISTRY:-ghcr.io/paruff}" # what the Tekton golden path pushes to
PROVIDER="${PROVIDER:-auto}"
TEST_IMAGE="${TEST_IMAGE:-busybox:1.36}"
TAG="plane-check"
FAILED=0
PASSED=0

pass() {
  echo "[PASS] $1"
  PASSED=$((PASSED + 1))
}
fail() {
  echo "[FAIL] $1"
  FAILED=$((FAILED + 1))
}

detect_provider() {
  case "${REGISTRY%%/*}" in
    ghcr.io) echo ghcr ;;
    *.amazonaws.com) echo ecr ;;
    *.azurecr.io) echo acr ;;
    gcr.io | *.gcr.io | *-docker.pkg.dev) echo gcr ;;
    registry.gitlab.com) echo gitlab ;;
    docker.io | registry-1.docker.io) echo dockerhub ;;
    *harbor*) echo harbor ;;
    *) echo generic ;;
  esac
}

# Print "user password" for the provider, or return 1 if nothing is available.
credentials() {
  if [ -n "${REGISTRY_USERNAME:-}" ] && [ -n "${REGISTRY_PASSWORD:-}" ]; then
    printf '%s\n%s\n' "$REGISTRY_USERNAME" "$REGISTRY_PASSWORD"
    return 0
  fi
  case "$PROVIDER" in
    ecr) command -v aws > /dev/null && printf 'AWS\n%s\n' "$(aws ecr get-login-password)" ;;
    acr) command -v az > /dev/null && printf '00000000-0000-0000-0000-000000000000\n%s\n' \
      "$(az acr login --name "${REGISTRY%%.*}" --expose-token --query accessToken -o tsv)" ;;
    gcr) command -v gcloud > /dev/null && printf 'oauth2accesstoken\n%s\n' "$(gcloud auth print-access-token)" ;;
    *) return 1 ;;
  esac
}

# Digest the registry reports for $1 (queries the registry, not local state).
remote_digest() { docker buildx imagetools inspect "$1" --format '{{.Manifest.Digest}}' 2> /dev/null; }
# Digest of the locally pulled $1 for its own repository (RepoDigests also lists the source image's).
local_digest() {
  docker image inspect --format '{{range .RepoDigests}}{{println .}}{{end}}' "$1" 2> /dev/null \
    | grep "^${1%:*}@" | head -1 | sed 's/.*@//'
}

main() {
  [ "$PROVIDER" = auto ] && PROVIDER="$(detect_provider)"
  local host="${REGISTRY%%/*}" ref="$REGISTRY/fawkes-registry-check:$TAG"
  echo "Registry: $REGISTRY (provider: $PROVIDER)"

  command -v docker > /dev/null || {
    fail "docker not found (use colima)"
    exit 1
  }

  # 1. v2 API reachable: 200 (open) or 401 (auth required) both prove the API.
  local code
  code="$(curl -s -o /dev/null -w '%{http_code}' --max-time 15 "https://$host/v2/" || true)"
  case "$code" in
    200 | 401) pass "v2 API reachable at https://$host/v2/ (HTTP $code)" ;;
    *) fail "v2 API at https://$host/v2/ returned HTTP $code" ;;
  esac

  # 2. Login
  local creds user pw
  if creds="$(credentials 2> /dev/null)" && [ -n "$creds" ]; then
    user="$(printf '%s' "$creds" | sed -n 1p)"
    pw="$(printf '%s' "$creds" | sed -n 2p)"
    if printf '%s' "$pw" | docker login "$host" -u "$user" --password-stdin > /dev/null 2>&1; then
      pass "login to $host"
    else
      fail "login to $host rejected"
    fi
  elif grep -q "\"$host\"" "${DOCKER_CONFIG:-$HOME/.docker}/config.json" 2> /dev/null; then
    # shortcut: only checks an entry exists; the push below proves it works.
    pass "using the existing docker login for $host"
  else
    fail "no credentials: set REGISTRY_USERNAME/REGISTRY_PASSWORD, docker login, or log in to the $PROVIDER CLI"
  fi

  # 3. Push, then pull back and compare digests.
  if docker pull -q --platform linux/amd64 "$TEST_IMAGE" > /dev/null 2>&1 && docker tag "$TEST_IMAGE" "$ref" \
    && docker push -q "$ref" > /dev/null 2>&1; then
    pass "push $ref"
    local want got
    want="$(remote_digest "$ref")"
    docker rmi "$ref" > /dev/null 2>&1 || true
    if docker pull -q --platform linux/amd64 "$ref" > /dev/null 2>&1; then
      got="$(local_digest "$ref")"
      if [ -n "$got" ] && [ "$want" = "$got" ]; then pass "pull round-trip digest matches the registry ($got)"; else fail "digest mismatch want=$want got=$got"; fi
    else
      fail "pull $ref"
    fi
    docker rmi "$ref" > /dev/null 2>&1 || true
  else
    fail "push $ref"
  fi

  # Remove the pushed test tag so no residue is left (#2724); ghcr only, needs gh with delete:packages.
  if [ "$PROVIDER" = ghcr ] && command -v gh > /dev/null; then
    local org="${REGISTRY#*/}" vid
    vid="$(gh api "/users/$org/packages/container/fawkes-registry-check/versions" --jq ".[]|select(.metadata.container.tags|index(\"$TAG\"))|.id" 2> /dev/null | head -1 || true)"
    if [ -n "$vid" ] && gh api -X DELETE "/users/$org/packages/container/fawkes-registry-check/versions/$vid" > /dev/null 2>&1; then
      pass "cleanup: deleted $ref"
    else
      echo "[WARN] could not delete $ref (needs gh token with delete:packages); remove it manually"
    fi
  fi

  # 4. Provider-specific extras
  if [ "$PROVIDER" = harbor ]; then
    if "$(dirname "$0")/validate-plane-registry-harbor.sh"; then pass "harbor extras"; else fail "harbor extras"; fi
  fi

  echo "Passed: $PASSED  Failed: $FAILED"
  [ "$FAILED" -eq 0 ]
}

main "$@"
