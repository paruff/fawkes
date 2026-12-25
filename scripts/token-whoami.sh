#!/usr/bin/env bash
# Say which GitHub token a Kubernetes Secret holds, without printing it (#2980). Match the
# expiry to your token list on GitHub. Reads only; uses the current kube context.
#
# Usage: token-whoami.sh <namespace> <secret> [owner/repo ...]
#   Prints each GitHub token's key name, prefix, expiry and scopes, and the HTTP status of
#   GET /user and, for each repo, of GET /repos/<owner/repo>/pulls.
# Example: token-whoami.sh fawkes tekton-gitops-github-token uFawkes/fawkes
# Exit: 0 checked, 1 no GitHub token in the Secret or no answer from GitHub, 2 usage error.
set +x # `bash -x` would trace the token
set -euo pipefail

usage() {
  sed -n 's/^# \{0,1\}//p' "$0" | sed -n '/^Usage/,/^Exit/p' >&2
  exit 2
}

[[ $# -ge 2 ]] || usage
namespace="$1" secret="$2"
shift 2
for repo in "$@"; do
  [[ "$repo" =~ ^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$ ]] || {
    echo "not an owner/repo: $repo" >&2
    usage
  }
done

# github_get <path>: the response headers, then the status on the last line (000: no answer).
# The token goes from printf, a shell builtin, to curl's stdin, so it is in no process's
# arguments. -q skips ~/.curlrc, which could turn on verbose output.
github_get() {
  printf 'header = "Authorization: Bearer %s"\n' "$token" \
    | curl -q -sS --max-time 30 --suppress-connect-headers -D - -o /dev/null \
      -w '%{http_code}' --config - "https://api.github.com$1"
}

# header <name>: that header's value in $response, or "none reported" if missing or empty.
header() {
  local line value=""
  while IFS= read -r line; do
    line="${line%$'\r'}"
    if [[ "$(tr '[:upper:]' '[:lower:]' <<< "${line%%:*}")" == "$1" ]]; then
      value="${line#*:}"
      value="${value#"${value%%[![:space:]]*}"}"
    fi
  done < <(printf '%s\n' "$response")
  echo "${value:-none reported}"
}

json="$(kubectl -n "$namespace" get secret "$secret" -o json)"
# jq's own error can quote the value, so it is replaced.
rows="$(printf '%s' "$json" \
  | jq -r '.data // {} | to_entries[] | [.key, (.value | @base64d)] | @tsv' 2> /dev/null)" || {
    echo "cannot decode Secret $namespace/$secret (is jq installed?)" >&2
    exit 1
  }
found=false failed=false
while IFS=$'\t' read -r key token; do
  [[ -n "$key" ]] || continue # a Secret with no data
  # Only what looks like a GitHub token is sent to GitHub.
  if [[ ! "$token" =~ ^(github_pat_|gh[opsu]_)[A-Za-z0-9_.-]+$ ]]; then
    echo "$key: not a GitHub token, not sent"
    continue
  fi
  found=true
  prefix="${BASH_REMATCH[1]}"
  response="$(github_get /user)" || failed=true
  echo "key:     $key"
  echo "prefix:  $prefix"
  echo "expiry:  $(header github-authentication-token-expiration)"
  echo "scopes:  $(header x-oauth-scopes)"
  echo "GET /user: ${response##*$'\n'}"
  for repo in "$@"; do
    response="$(github_get "/repos/$repo/pulls")" || failed=true
    echo "GET /repos/$repo/pulls: ${response##*$'\n'}"
  done
done < <(printf '%s\n' "$rows")

if ! $found; then
  echo "no GitHub token in Secret $namespace/$secret" >&2
  exit 1
fi
if $failed; then
  echo "GitHub did not answer every request (status 000)" >&2
  exit 1
fi
