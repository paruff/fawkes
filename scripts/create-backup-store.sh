#!/usr/bin/env bash
# Make this cluster's Postgres backup store (#3486). Both clusters sync the same manifests, but each
# writes backups to its own container in the platform backup storage account, so the ObjectStore is
# made here, per cluster, rather than in git. Puts the account key in this cluster's OpenBao (External
# Secrets turns it into Secret fawkes/db-shared-backups), then applies the ObjectStore that the shared
# Postgres cluster and scripts/check-postgres-restore.py read. Needs az signed in and the kubectl
# context of the cluster, and refuses to run when the context's nodes don't match it. Safe to re-run: it
# replaces the stored key and re-applies the store.
#
# Usage: create-backup-store.sh <storage account> <aks|k3s-lan> [--print]
#   --print   only print the ObjectStore; reads no key and changes nothing
# Example: create-backup-store.sh fawkesdevpltbkp k3s-lan
set -euo pipefail

usage() {
  sed -n 's/^# \{0,1\}//p' "$0" | sed -n '/^Usage/,/^Example/p' >&2
  exit 2
}

[[ $# -eq 2 || ($# -eq 3 && "$3" == --print) ]] || usage
account="$1" container="$2"
[[ "$account" =~ ^[a-z0-9]{3,24}$ ]] || usage
[[ "$container" == aks || "$container" == k3s-lan ]] || usage

object_store() {
  cat << YAML
apiVersion: barmancloud.cnpg.io/v1
kind: ObjectStore
metadata:
  name: db-shared-backups
  namespace: fawkes
spec:
  retentionPolicy: "14d"
  configuration:
    destinationPath: https://${account}.blob.core.windows.net/${container}
    azureCredentials:
      storageAccount: {name: db-shared-backups, key: AZURE_STORAGE_ACCOUNT}
      storageKey: {name: db-shared-backups, key: AZURE_STORAGE_KEY}
    wal:
      compression: gzip
    data:
      compression: gzip
YAML
}

if [[ $# -eq 3 ]]; then
  object_store
  exit 0
fi

# Check the cluster before any change, as create-cluster-issuer.sh does (#3700, #3742).
aks_nodes="$(kubectl get nodes -l kubernetes.azure.com/cluster -o name)"
if [[ "$container" == aks && -z "$aks_nodes" ]]; then
  echo "the current kubectl context is not AKS; switch to fawkes-dev-aks and run again" >&2
  exit 1
fi
if [[ "$container" == k3s-lan && -n "$aks_nodes" ]]; then
  echo "the current kubectl context is AKS; switch to k3s-lan and run again" >&2
  exit 1
fi

key="$(az storage account keys list --account-name "$account" --query '[0].value' --output tsv)"
[[ -n "$key" ]] || {
  echo "no key for storage account $account; nothing changed" >&2
  exit 1
}
printf '%s' "$key" | "$(dirname "${BASH_SOURCE[0]}")/put-secret.sh" fawkes db-shared-backups \
  AZURE_STORAGE_ACCOUNT="$account" AZURE_STORAGE_KEY=-
object_store | kubectl apply -f -
