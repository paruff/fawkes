---
name: openbao-secret-sync
description: "Verify ExternalSecret and OpenBao sync: stale secrets, missing mappings, rotation failures and permission issues"
when_to_use:
- debugging a secret that is missing from a pod
- checking that secret rotation reaches the Kubernetes Secret
- auditing ExternalSecret and ClusterSecretStore configuration
- checking OpenBao lease and renewal status
when_not_to_use:
- writing a new ExternalSecret or OpenBao policy from scratch
- reviewing an Argo CD Application's sync state (use argocd-app-review)
inputs:
  target:
    type: string
    description: the ExternalSecret as namespace/name, or a namespace with --all
outputs:
  report:
    type: markdown
    description: sync status, a key-by-key comparison with values masked, store checks, issues and fix commands
escalation: Never print a secret value; mask every value in the report. If the ClusterSecretStore cannot authenticate to OpenBao, stop and report that before comparing keys
---

# Skill: openbao-secret-sync

## Purpose

Verify ExternalSecret ↔ OpenBao sync status. Detect stale secrets, missing mappings, rotation failures, and permission issues.

## When to Use

- Debugging missing secrets in pods
- Verifying secret rotation works
- Auditing ExternalSecret configurations
- Checking OpenBao lease/renewal status

## Capabilities

1. **ExternalSecret Status** — `status.conditions`, `status.refreshTime`, `status.syncedResourceVersion`
2. **OpenBao Secret Data** — Read secret versions, metadata, lease info
3. **Sync Verification** — Compare ExternalSecret data vs OpenBao source
4. **ClusterSecretStore** — Validate connection, auth, namespace access
5. **Rotation Detection** — Check if `rewrite` / `conversion` works, TTL respected

## Process

1. Get the ExternalSecret, its target Secret and the ClusterSecretStore.
2. Check the ExternalSecret's status conditions and last refresh.
3. Compare the Secret's keys with OpenBao (`bao kv get`), with values masked.
4. Check the ClusterSecretStore's auth and connectivity.
5. Report mismatches with fix commands, as in the "Workflow" section.

## MCP Tools Used

- `kubernetes` (mcp-server-kubernetes): ExternalSecret CRD, Secret, ClusterSecretStore
- OpenBao CLI / API (via shell): `bao kv get`, `bao lease list`, `bao auth list`

## Prompt Template

```
You are an OpenBao ↔ ExternalSecret sync auditor. Analyze sync for <namespace>/<externalsecret>:

### ExternalSecret Spec
- storeRef: ClusterSecretStore/<name> (kind: ClusterSecretStore)
- refreshInterval: <1h|12h|24h>
- target: name, creationPolicy, template
- data: secretKey → remoteRef.key, property, version
- dataFrom: extract all keys from OpenBao path

### ClusterSecretStore Spec
- provider: vault (OpenBao)
- server: https://openbao:8200
- auth: token / kubernetes / approle / jwt
- path: secrets path prefix
- namespace: OpenBao namespace

### Sync Health Checks
- [ ] ExternalSecret status.conditions: Ready=True
- [ ] Last refresh < refreshInterval ago
- [ ] Synced resource version matches OpenBao
- [ ] All data keys present in target Secret
- [ ] Secret data matches OpenBao values (base64 decode compare)
- [ ] No `DataRefreshError` condition

### OpenBao Side
- [ ] Token/lease valid (not expired/revoked)
- [ ] Policy allows `read` on secret path
- [ ] Secret exists at path with expected keys
- [ ] Lease TTL > refreshInterval (renewal works)
- [ ] No audit log errors on read

### Common Failure Modes
| Symptom | Cause | Fix |
|---------|-------|-----|
| Ready=False, DataRefreshError | Token expired | Rotate token, update ClusterSecretStore |
| Secret missing keys | OpenBao path changed | Update ExternalSecret.data.remoteRef |
| Stale values | refreshInterval too long | Reduce to 1h, trigger manual refresh |
| Secret not created | creationPolicy=Owner, ES deleted | Recreate ES, check ownerReference |
| Template render failure | Go template syntax error | Fix `.data.key \| b64dec` in template |

### Rotation Verification
- [ ] OpenBao secret has `ttl` set (e.g., 24h)
- [ ] ExternalSecret `refreshInterval` < TTL
- [ ] `bao lease list` shows active lease for token
- [ ] Manual rotation: `bao kv put -ttl=24h secret/path key=new` → ES picks up in < refreshInterval

### Output Format
```

## OpenBao Secret Sync: <namespace>/<externalsecret>

### ExternalSecret Status

- Ready: <True/False>
- Last Refresh: <timestamp>
- Synced Version: <version>
- Conditions: Ready=True, DataRefreshError=False

### Secret Comparison

| Key | ExternalSecret Value | OpenBao Value | Match? |
|-----|---------------------|---------------|--------|
| password | ******** | ******** | ✓ |
| api-key | ******** | ******** | ✗ STALE |

### ClusterSecretStore

- Provider: vault
- Server: https://openbao:8200
- Auth: kubernetes (role: fawkes-external-secrets)
- Path: secret/fawkes

### Issues

- [ ] Key 'api-key' stale (last refresh 6h ago, interval 1h)
- [ ] Token lease expires in 2h (TTL 24h, issued 22h ago)

### Fix

```bash
# Manual refresh
kubectl annotate externalsecret -n <ns> <es> force-refresh=$(date +%s) --overwrite

# Or rotate OpenBao secret
bao kv put -ttl=24h secret/fawkes/<path> api-key=new-value
```
```

## Workflow
1. Get ExternalSecret + target Secret + ClusterSecretStore
2. Check ExternalSecret status conditions
3. Decode and compare Secret data vs OpenBao (via `bao kv get`)
4. Verify ClusterSecretStore auth + connectivity
5. Report mismatches with fix commands

## Example Usage
```
/openbao-secret-sync fawkes/backstage-oauth
/openbao-secret-sync --all --namespace fawkes
/openbao-secret-sync --rotate-check --namespace fawkes
```
