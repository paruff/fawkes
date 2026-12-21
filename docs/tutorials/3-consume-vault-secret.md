---
title: Consume a Secret from OpenBao
description: Store a secret in OpenBao and use it in your service through External Secrets
---

# Consume a Secret from OpenBao

**Time to Complete**: 20 minutes
**Goal**: Replace a hardcoded value in your service with a secret that OpenBao stores and External Secrets copies into a Kubernetes Secret.

## What You'll Learn

By the end of this tutorial, you will have:

1. ✅ Stored a secret in OpenBao with `scripts/put-secret.sh`
2. ✅ Asked External Secrets to copy it into your namespace with an `ExternalSecret`
3. ✅ Used the resulting Kubernetes Secret in your Deployment
4. ✅ Rotated the secret and rolled your pods onto the new value

## How It Fits Together

Fawkes keeps secrets in OpenBao ([ADR-037](../adr/ADR-037%20openbao-secrets-management.md)), in the KV v2 mount `secret/`, one path per secret: `secret/<namespace>/<name>`. Your service never talks to OpenBao. The External Secrets Operator reads the path through a `ClusterSecretStore` and writes a normal Kubernetes Secret, which your Deployment uses like any other.

Each golden-path environment has its own store, which can read only that environment's secrets:

| Namespace | ClusterSecretStore | Can read |
|---|---|---|
| `staging` | `openbao-staging` | `secret/staging/*` |
| `prod` | `openbao-prod` | `secret/prod/*` |

The shared `openbao` store serves only the platform namespaces (`fawkes`, `monitoring`, `argocd`, `kyverno`); it is not for application secrets.

## Prerequisites

Before you begin, ensure you have:

- [ ] Completed [Tutorial 1: Deploy Your First Service](1-deploy-first-service.md), with your service running in `staging`
- [ ] `kubectl` access to the cluster, including the `openbao` namespace (the script below runs there), or a platform admin to run step 1 for you
- [ ] `jq` installed, and a clone of the Fawkes repository (for `scripts/put-secret.sh`)

!!! info "Why not a plain Kubernetes Secret in Git?"
    A Secret committed to Git is readable by everyone who can read the repository, forever. OpenBao keeps the value out of Git, and the `ExternalSecret` you commit names only where the value lives. [Learn more about the Zero Trust model](../explanation/security/zero-trust-model.md).

## Step 1: Store the Secret in OpenBao

Use `scripts/put-secret.sh <namespace> <name> <key>=<value>`. Read the value from stdin (`key=-`) so it never lands in your shell history:

```bash
printf '%s' "$DB_PASSWORD" | ./scripts/put-secret.sh staging hello-fawkes-db password=-
```

Expected output:

```text
stored  staging/hello-fawkes-db (keys: password)
```

The script logs in to OpenBao with a ten-minute token for the `secrets-writer` role and stores the value at `secret/staging/hello-fawkes-db`. Writing again replaces every key at that path, so pass all of them each time. `key=@file` reads a value from a file.

## Step 2: Ask External Secrets for It

Commit this next to your service's manifests (in your gitops repo, under the staging overlay):

```yaml
apiVersion: external-secrets.io/v1
kind: ExternalSecret
metadata:
  name: hello-fawkes-db
  namespace: staging
spec:
  secretStoreRef:
    kind: ClusterSecretStore
    name: openbao-staging
  target:
    name: hello-fawkes-db
  dataFrom:
    - extract:
        key: staging/hello-fawkes-db
```

`dataFrom.extract` copies every key at the path, so the Kubernetes Secret `hello-fawkes-db` gets a `password` key. After Argo CD syncs, check it:

```bash
kubectl -n staging get externalsecret hello-fawkes-db
```

The `STATUS` column should read `SecretSynced` and `READY` should be `True`.

## Step 3: Use the Secret in Your Deployment

Reference the Kubernetes Secret as usual, for example as an environment variable:

```yaml
spec:
  template:
    spec:
      containers:
        - name: hello-fawkes
          env:
            - name: DB_PASSWORD
              valueFrom:
                secretKeyRef:
                  name: hello-fawkes-db
                  key: password
```

Commit and let Argo CD sync. Confirm the variable is set without printing it:

```bash
kubectl -n staging exec deploy/hello-fawkes -- sh -c 'test -n "$DB_PASSWORD" && echo set'
```

## Step 4: Rotate the Secret

Store the new value the same way:

```bash
printf '%s' "$NEW_DB_PASSWORD" | ./scripts/put-secret.sh staging hello-fawkes-db password=-
```

External Secrets refreshes the Kubernetes Secret within its refresh interval (one hour by default). To copy it now:

```bash
kubectl -n staging annotate externalsecret hello-fawkes-db force-sync="$(date +%s)" --overwrite
```

Environment variables are read when a container starts, so restart the pods to pick up the new value:

```bash
kubectl -n staging rollout restart deploy/hello-fawkes
```

A value mounted as a file instead updates in the running pod after a short delay.

## What You've Accomplished

- A secret value lives only in OpenBao; Git holds only where to find it.
- Your service reads it from a Kubernetes Secret that External Secrets keeps current.
- Your environment's store can read only that environment's secrets.

## Troubleshooting

### The ExternalSecret shows `SecretSyncedError`

```bash
kubectl -n staging describe externalsecret hello-fawkes-db
```

- **The secret does not exist**: nothing is stored at that path yet. Run step 1, and check that the `key` is `<namespace>/<name>`.
- **Permission denied**: the key is outside what the store may read, for example a `prod/...` key from `staging`. Use your own environment's prefix.

### The store is not ready

```bash
kubectl get clustersecretstore openbao-staging
```

OpenBao creates the `external-secrets-staging` and `external-secrets-prod` roles when it first starts. On a cluster whose OpenBao started before those roles existed, `openbao-staging` and `openbao-prod` are not applied (see `platform/apps/openbao-secrets/environment-stores.yaml`) and `ghcr-pull` uses the shared `openbao` store until OpenBao is started fresh.

### `put-secret.sh` fails

- **cannot get a token for openbao/openbao-secrets-writer**: your `kubectl` user can't create tokens in the `openbao` namespace. Ask a platform admin to run step 1.
- **not a namespace/name**: both parts must be lowercase Kubernetes names, such as `staging/hello-fawkes-db`.

## Learn More

- **[ADR-037: OpenBao for secrets management](../adr/ADR-037%20openbao-secrets-management.md)**: why OpenBao, and how it is set up
- **[Multi-provider setup](../MULTI_PROVIDER_SETUP.md)**: which secrets are put in by hand, and how
