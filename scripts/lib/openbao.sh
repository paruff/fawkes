#!/usr/bin/env bash
# Write access to OpenBao for store-secrets.sh and put-secret.sh (ADR-037). They log
# in as the secrets-writer role with a short-lived token for its service account.
# Sourced, not run: callers set `set -euo pipefail`.

# kubectl prints the token with no newline; add one so in_bao reads it as a line.
writer_token() {
  local token
  token="$(kubectl -n openbao create token openbao-secrets-writer --duration=10m)" || {
    echo "cannot get a token for openbao/openbao-secrets-writer" >&2
    exit 1
  }
  printf '%s\n' "$token"
}

# check_path <namespace/name>: the path goes into a shell command in the pod, so
# allow only Kubernetes names.
check_path() {
  [[ "$1" =~ ^[a-z0-9-]+/[a-z0-9.-]+$ ]] || {
    echo "not a namespace/name: $1" >&2
    exit 1
  }
}

# in_bao <command>: runs <command> in the OpenBao pod, logged in as secrets-writer.
# stdin: the token on the first line, then the command's own input. The token is
# passed only on stdin and never leaves the pod.
in_bao() {
  kubectl -n openbao exec -i openbao-0 -- sh -c '
    export BAO_ADDR=http://127.0.0.1:8200
    read -r jwt
    BAO_TOKEN="$(echo "$jwt" | bao write -field=token auth/kubernetes/login role=secrets-writer jwt=-)" || exit 3
    export BAO_TOKEN
    '"$1"
}

# bao_put <path> <json> [cas]: stores a JSON object of non-empty strings, or exits.
# cas=0 makes the write create-only: it fails if the key already exists.
bao_put() {
  check_path "$1"
  if [[ "$(jq -r '[.[]] | length > 0 and all(type == "string" and length > 0)' <<< "$2")" != true ]]; then
    echo "refusing to store an empty value in $1" >&2
    exit 1
  fi
  { writer_token && printf '%s\n' "$2"; } | in_bao "bao kv put -mount=secret${3:+ -cas=$3} $1 - > /dev/null"
}

# wait_for_openbao [timeout]: `kubectl wait` fails at once on a pod that does not exist,
# and on a fresh cluster Argo CD has not created it yet, so first wait for it to appear.
wait_for_openbao() {
  local tries="${OPENBAO_APPEAR_TRIES:-120}"
  until kubectl -n openbao get pod openbao-0 > /dev/null 2>&1; do
    ((tries-- > 1)) || {
      echo "openbao/openbao-0 was not created: check the openbao Application in Argo CD" >&2
      exit 1
    }
    sleep "${OPENBAO_POLL:-5}"
  done
  kubectl -n openbao wait --for=condition=Ready pod/openbao-0 --timeout="${1:-600s}" > /dev/null
}
