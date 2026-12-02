---
description: Seal secrets with kubeseal for ArgoCD/ExternalSecrets
agent: fast
---
Seal a secret value using kubeseal for use with SealedSecrets or ExternalSecrets.

## Usage

```
/openbao-seal <secret-name> <key> <value> [--namespace <ns>] [--cert <cert-path>] [--scope <scope>]
```

## Parameters

- `secret-name` — Name of the SealedSecret/Secret (required)
- `key` — Key in the secret data (required)
- `value` — Plaintext value to seal (required)
- `--namespace` — Target namespace (default: fawkes)
- `--cert` — Path to sealing cert (default: fetch from cluster)
- `--scope` — Sealing scope: strict, namespace-wide, cluster-wide (default: namespace-wide)

## Examples

```
/openbao-seal backstage-oauth github-client-secret "ghs_xxxxx" --namespace fawkes
/openbao-seal argocd-admin password "supersecret" --scope cluster-wide
/openbao-seal external-dns azure-client-secret "xxxx" --cert ./pub-cert.pem
```

## Implementation

```bash
#!/bin/bash
set -euo pipefail

SECRET_NAME="${1:-}"
KEY="${2:-}"
VALUE="${3:-}"
NAMESPACE="fawkes"
SCOPE="namespace-wide"
CERT=""

shift 3 || true
while [[ $# -gt 0 ]]; do
    case $1 in
        --namespace)
            NAMESPACE="$2"
            shift 2
            ;;
        --cert)
            CERT="$2"
            shift 2
            ;;
        --scope)
            SCOPE="$2"
            shift 2
            ;;
        *)
            echo "Unknown option: $1"
            exit 1
            ;;
    esac
done

if [[ -z "$SECRET_NAME" || -z "$KEY" || -z "$VALUE" ]]; then
    echo "Usage: /openbao-seal <secret-name> <key> <value> [--namespace <ns>] [--cert <cert>] [--scope <scope>]"
    exit 1
fi

# Fetch cert from cluster if not provided
if [[ -z "$CERT" ]]; then
    echo "Fetching sealing cert from cluster..."
    CERT=$(kubectl get secret -n sealed-secrets sealed-secrets-key -o jsonpath='{.data.tls\.crt}' | base64 -d)
    if [[ -z "$CERT" ]]; then
        echo "Failed to fetch cert from sealed-secrets controller"
        exit 1
    fi
    CERT_FILE=$(mktemp)
    echo "$CERT" > "$CERT_FILE"
    CERT="$CERT_FILE"
fi

# Create temporary secret YAML
SECRET_YAML=$(mktemp)
cat > "$SECRET_YAML" <<EOF
apiVersion: v1
kind: Secret
metadata:
  name: $SECRET_NAME
  namespace: $NAMESPACE
type: Opaque
stringData:
  $KEY: "$VALUE"
EOF

# Seal it
echo "Sealing $SECRET_NAME/$KEY for namespace $NAMESPACE (scope: $SCOPE)..."
kubeseal \
    --cert "$CERT" \
    --scope "$SCOPE" \
    --format yaml \
    < "$SECRET_YAML"

# Cleanup
rm -f "$SECRET_YAML"
[[ -n "$CERT_FILE" ]] && rm -f "$CERT_FILE"
```

## Expected Output

```yaml
apiVersion: bitnami.com/v1alpha1
kind: SealedSecret
metadata:
  name: backstage-oauth
  namespace: fawkes
spec:
  encryptedData:
    github-client-secret: AgBy3... (base64 encrypted)
  template:
    metadata:
      name: backstage-oauth
      namespace: fawkes
    type: Opaque
```
