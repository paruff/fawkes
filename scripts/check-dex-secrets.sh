#!/usr/bin/env bash
# Stop before an Argo CD apply when a Secret that Dex's config names isn't there (#3463).
# Argo CD leaves an unresolved $secret:key in dex.config as literal text, and for a static client that
# text, published in this repo, would then be the client secret.
# Uses the current kubectl context. Prints Secret and key names only, never values.
#
# Usage: check-dex-secrets.sh <Helm values file>
set -euo pipefail

file="${1:?usage: $0 <Helm values file>}"
refs="$(sed 's/^ *#.*//' "$file" | grep -oE '\$[a-z0-9][a-z0-9.-]*:[A-Za-z0-9_.-]+' | sort -u)" || {
  echo "no \$secret:key references in $file: nothing to check" >&2
  exit 1
}

# read_field <secret> <jsonpath>: kubectl's own error, such as NotFound or Forbidden, goes to stderr.
read_field() { kubectl -n argocd get secret "$1" -o "jsonpath=$2"; }

bad=0
while IFS=: read -r name key; do
  name="${name#\$}"
  if ! label="$(read_field "$name" "{.metadata.labels['app\.kubernetes\.io/part-of']}")"; then
    echo "::error::cannot read Secret argocd/$name, which Dex's config names" >&2
    bad=1
  elif [[ "$label" != argocd ]]; then
    echo "::error::Secret argocd/$name has no label app.kubernetes.io/part-of=argocd, so Argo CD won't read it" >&2
    bad=1
  elif [[ -z "$(read_field "$name" "{.data['${key//./\\.}']}")" ]]; then
    echo "::error::Secret argocd/$name has no value for $key" >&2
    bad=1
  else
    echo "ok $name:$key"
  fi
done <<< "$refs"

if [[ "$bad" -ne 0 ]]; then
  echo "Generated secrets: scripts/store-secrets.sh. Ones only a person has: scripts/put-secret.sh." >&2
  exit 1
fi
