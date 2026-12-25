# Plan: move secrets to OpenBao

Traces to [intent.md](intent.md). Goal issue: #2380. Status is on the board.

## Approach

- **Unseal.** OpenBao's built-in static seal reads a 32-byte key from Secret
  `openbao/openbao-unseal-key`. `bootstrap-secrets.sh` creates it once per
  cluster, before Argo CD starts OpenBao. Anyone who can read that Secret can
  decrypt OpenBao's storage; the Azure Key Vault seal (a follow-up issue) removes
  that on AKS.
- **Initialization.** OpenBao's `initialize` blocks run once, on first start:
  a KV v2 mount at `secret/`, Kubernetes login, a read-only role for External
  Secrets and a write role for `store-secrets.sh`. OpenBao revokes the root
  token afterwards, and the static seal creates no recovery keys.
- **One replica**, the chart's `pebbledb` storage on a 2 Gi volume. Storage is lost when a cluster
  is destroyed, like the Kubernetes Secrets today; backups are #2467.

## Pull requests

| PR | Change |
| --- | --- |
| 1 | OpenBao Application, the unseal key, this plan |
| 2 | Delete Vault and the CSI driver; `dev-up.sh`, the version guard, the inventory |
| 3 | External Secrets in the default set, a `ClusterSecretStore` for OpenBao, `store-secrets.sh` writes into OpenBao after Argo CD starts it, an `ExternalSecret` per generated Secret |
| 4 | The hand-pasted tokens move into OpenBao (runbook); ADR-037 marked implemented, ADR-015 superseded |
| 5 | `scripts/token-whoami.sh` says which GitHub token a Secret holds without printing it (#2980); verified by `tests/bats/unit/test_token_whoami.bats`, which fails if the token is in the output or in any process argument |

`scripts/dev-up.sh` (local k3d) applies the same three Applications and runs the
same two scripts, so local clusters get OpenBao too (owner, 2026-12-01).

## Risks

| Risk | Mitigation |
| --- | --- |
| A failed `initialize` request stops the server, and initialization never runs again on the same storage | Each request was run against OpenBao 2.7.3 before merge. Recovery: delete the PVC (nothing is stored yet) |
| Deleting the unseal key makes the data unreadable | `ensure_secret` never replaces it. It is listed beside the database credentials in the runbook (PR 4) |
| An existing cluster whose Secrets predate OpenBao | PR 3 copies existing values into OpenBao before an `ExternalSecret` takes the Secret over, so no password changes |

## Verification Strategy

- `tests/unit/test_openbao_app.py`; the version guard.
- Before merge: OpenBao 2.7.3 in Docker with the rendered config: initialized,
  unsealed with the static seal, unsealed again after a restart, and
  initialization ran once.
- PR 2 changes nothing that is deployed: no ApplicationSet or script
  installed Vault. `tests/unit/test_no_vault.py`, and the version guard passes
  without the `chart:vault` exception.
- PR 4: `tests/bats/unit/test_put_secret.bats`; on AKS, a cosign key pair put
  with `put-secret.sh` reaches `fawkes/cosign-signing-key`. The pipeline signing
  with it is checked on the first golden-path run after the owner puts the
  other tokens.
- `dev-up.sh`: `tests/unit/test_dev_up_openbao.py`, and its OpenBao step run on
  a throwaway k3s cluster: OpenBao unsealed, every generated Secret created.
- The fresh-cluster wait: `tests/bats/unit/test_store_secrets.bats`.
- On AKS, for each PR: the `openbao` Application is Synced and Healthy;
  `sys/seal-status` reports initialized and unsealed; a token from the
  `external-secrets` role reads `secret/data/*` and is denied writes and `sys/`.
  From PR 3: every generated Secret is created by External Secrets with its old
  value, and the platform converges as before.
- 25 Dec 2026, `store-secrets.sh` never replaces a stored value because a read failed: `bao kv get` exits 2 for a missing key
  and for every API error (seen on AKS), so the script now goes by the message, and copying an old Kubernetes Secret is
  create-only too. Red first in `tests/bats/unit/test_store_secrets.bats` (3 failed).
