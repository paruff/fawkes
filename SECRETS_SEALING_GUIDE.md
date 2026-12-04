# Sealing 15 Secrets (#1797) - Live Cluster Guide

## Prerequisites

- Access to `fawkes-dev-aks` cluster with admin permissions
- `kubeseal` CLI installed (`brew install kubeseal` or download from GitHub)
- Sealed Secrets controller deployed and healthy in cluster

## Step 1: Get Sealed Secrets Public Key

```bash
# Get the certificate from the cluster
kubeseal --fetch-cert \
  --controller-name=sealed-secrets \
  --controller-namespace=sealed-secrets \
  > sealed-secrets.pem

# Or if using a different namespace/name:
kubeseal --fetch-cert \
  --controller-name=sealed-secrets-controller \
  --controller-namespace=sealed-secrets \
  > sealed-secrets.pem
```

## Step 2: Identify the 15 Secrets to Seal

From the gitops repos and platform configs, the 15 `CHANGE_ME_*` placeholders are:

| Secret Name | Namespace | Description |
|-------------|-----------|-------------|
| `tekton-gitops-github-token` | `fawkes` | GH token for Tekton gitops-promote |
| `sonarqube-scan-token` | `fawkes` | SonarCloud/SonarQube token |
| `cosign-signing-key` | `fawkes` | Cosign private key + password |
| `ghcr-push-creds` | `fawkes` | GHCR docker registry credentials |
| `argocd-initial-admin-secret` | `argocd` | ArgoCD admin password |
| `grafana-admin-credentials` | `monitoring` | Grafana admin user/pass |
| `openbao-unseal-key` | `openbao` | OpenBao unseal key (critical!) |
| `db-space-metrics-credentials` | `fawkes` | Space metrics DB URI |
| `db-datahub-credentials` | `fawkes` | DataHub DB credentials |
| `datahub-auth-secrets` | `fawkes` | DataHub auth tokens |
| `datahub-encryption-secrets` | `fawkes` | DataHub encryption keys |
| `mysql-secrets` | `fawkes` | MySQL root password (legacy) |
| `ghcr-pull-secret` | `fawkes` | GHCR pull secret for images |
| `argocd-repo-server-tls` | `argocd` | ArgoCD repo server TLS |
| `tekton-gitops-github-token` | `fawkes` | Duplicate? Verify |

## Step 3: Seal Each Secret

```bash
# Example for each secret:
kubeseal --cert sealed-secrets.pem \
  --namespace <namespace> \
  --name <secret-name> \
  --scope cluster-wide \
  -o yaml < <(kubectl create secret generic <secret-name> \
    --namespace <namespace> \
    --from-literal=key=value \
    --dry-run=client -o yaml) > sealed-<secret-name>.yaml

# For secrets with multiple keys:
kubeseal --cert sealed-secrets.pem \
  --namespace argocd \
  --name argocd-initial-admin-secret \
  -o yaml < <(kubectl create secret generic argocd-initial-admin-secret \
    --namespace argocd \
    --from-literal=admin.password='<actual-password>' \
    --dry-run=client -o yaml) > sealed-argocd-initial-admin-secret.yaml
```

## Step 4: Commit Sealed Secrets

```bash
# Add to gitops repos or platform/apps/
git add sealed-*.yaml
git commit -m "seal: seal 15 secrets for production

- Sealed 15 secrets using kubeseal
- Removed all CHANGE_ME_* placeholders
- Unblocks Backstage deployment
- Fixes plaintext credentials in Git"

git push origin <branch>
```

## Step 5: Verify

```bash
# Check sealed secrets are deployed
kubectl get sealedsecrets -A

# Verify they decrypt correctly
kubectl get secret <name> -n <namespace> -o yaml
```
