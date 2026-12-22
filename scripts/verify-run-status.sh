#!/usr/bin/env bash
# One read of a verify-release-cluster run: its unfinished or unsuccessful steps, then what is left in
# the verification group and the state of the two Terraform state leases. It only reads.
# Usage: scripts/verify-run-status.sh <run-id> [repo]   (default repo uFawkes/fawkes)
set -euo pipefail

run="${1:?usage: verify-run-status.sh <run-id> [repo]}"
repo="${2:-uFawkes/fawkes}"

gh run view "$run" --repo "$repo" --json status,conclusion,jobs \
  -q '.status+" "+(.conclusion//""), (.jobs[].steps[] | select(.status!="completed" or (.conclusion!="success" and .conclusion!="skipped")) | "  "+.name+" : "+.status+" "+(.conclusion//""))'
date -u
echo "resources in fawkes-verify-rg: $(az resource list -g fawkes-verify-rg --query 'length(@)' -o tsv 2> /dev/null || echo unknown)"
for key in verify-release-aks verify-release-argocd; do
  printf '%s lease: ' "$key"
  az storage blob show --account-name fawkestfstate01 --container-name tfstate --name "$key.tfstate" \
    --auth-mode login --query properties.lease.state -o tsv 2> /dev/null || echo unknown
done
