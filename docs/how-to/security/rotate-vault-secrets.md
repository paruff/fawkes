---
title: Rotate a Secret in OpenBao
description: Replace a secret stored in OpenBao and roll the workloads that use it
---

# Rotate a Secret in OpenBao

## Goal

Replace a secret stored in OpenBao (a token, an API key, a password) and get every workload that uses it onto the new value.

Fawkes keeps secrets in OpenBao ([ADR-037](../../adr/ADR-037%20openbao-secrets-management.md)) at `secret/<namespace>/<name>`. External Secrets copies each one into the Kubernetes Secret of the same name, listed in `platform/apps/openbao-secrets/externalsecrets.yaml` for the platform and in each service's gitops repo for applications. Workloads read only the Kubernetes Secret.

## Prerequisites

- `kubectl` access to the cluster, including the `openbao` namespace (`scripts/put-secret.sh` runs there)
- `jq` and a clone of the Fawkes repository
- Access to the system that issues the credential (GitHub for a token, the database for a password), to create the new value and revoke the old one

## Steps

### 1. Find the secret and what uses it

List the ExternalSecrets and the OpenBao key each one reads:

```bash
kubectl get externalsecret -A \
  -o custom-columns='NAMESPACE:.metadata.namespace,NAME:.metadata.name,KEY:.spec.dataFrom[0].extract.key'
```

Find the workloads that mount or read the Kubernetes Secret (here `fawkes/backstage-github-credentials`):

```bash
kubectl -n fawkes get deploy,statefulset -o json \
  | jq -r '.items[] | select(tostring | contains("backstage-github-credentials")) | "\(.kind)/\(.metadata.name)"'
```

Read which keys the secret holds, without printing the values:

```bash
kubectl -n fawkes get secret backstage-github-credentials -o json | jq -r '.data | keys[]'
```

### 2. Create the new value at its source

Create the new credential where it is issued (a new GitHub token, a new database password), but keep the old one working until step 6. For a password that a server inside the cluster checks, such as a database user's, change it on that server in the same window.

### 3. Store the new value in OpenBao

`put-secret.sh` replaces every key at the path, so pass all of them, the unchanged ones too. Read values from stdin or files so they stay out of your shell history:

```bash
printf '%s' "$NEW_TOKEN" | ./scripts/put-secret.sh fawkes backstage-github-credentials token=-
```

Expected output:

```text
stored  fawkes/backstage-github-credentials (keys: token)
```

For several keys, give one `key=@file` per key (only one key can come from stdin).

### 4. Copy it into the Kubernetes Secret now

External Secrets refreshes within an hour by default. To copy it at once:

```bash
kubectl -n fawkes annotate externalsecret backstage-github-credentials force-sync="$(date +%s)" --overwrite
kubectl -n fawkes get externalsecret backstage-github-credentials
```

The `STATUS` column should read `SecretSynced`.

### 5. Restart what reads it

A value read from an environment variable changes only when the container restarts:

```bash
kubectl -n fawkes rollout restart deploy/backstage
kubectl -n fawkes rollout status deploy/backstage
```

A value mounted as a file updates in the running pod after a short delay, but the application may have read it only at start, so restart it too unless you know it rereads the file.

### 6. Check, then revoke the old credential

Confirm the workload works with the new value (its health check, logs, or the feature that uses the secret). Then revoke the old credential at its source, so a copy of it elsewhere stops working.

## Secrets the platform generates

`scripts/store-secrets.sh` creates the platform's generated secrets (database passwords and similar) on a fresh cluster and never replaces a value already in OpenBao. To rotate one of them, follow the steps above with `put-secret.sh`, changing the password on its server in step 2.

## Troubleshooting

- **`SecretSyncedError`** after step 4: `kubectl -n <namespace> describe externalsecret <name>` gives the reason; usually the key in OpenBao doesn't match the ExternalSecret's `key`.
- **cannot get a token for openbao/openbao-secrets-writer**: your `kubectl` user can't create tokens in the `openbao` namespace. Ask a platform admin to run step 3.
- **refusing to store an empty value**: one of the values was empty, often a variable that wasn't set. Nothing was stored.

## Related

- [Tutorial: Consume a Secret from OpenBao](../../tutorials/3-consume-vault-secret.md)
- [Multi-provider setup](../../MULTI_PROVIDER_SETUP.md): which secrets are put in by hand
