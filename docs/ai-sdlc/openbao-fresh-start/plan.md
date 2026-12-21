# Plan: start OpenBao fresh on k3s-lan, then AKS

OpenBao applies its `initialize` blocks once, on first start (ADR-037, #2529). That is when it creates `roles-admin` and the
per-environment roles `external-secrets-staging` and `external-secrets-prod` (#2601, #3371). Both running instances started
before those existed (AKS 2026-12-01, k3s-lan 2026-12-08), and no root token exists to add them (ADR-037). So the only way to get
them is storage that is new: a fresh start. This plan does that without losing a stored secret and without deleting the old
volume. Related: #3428 (the symptom, fixed by #3431), `docs/ai-sdlc/ghcr-publish/plan.md` (Task 3, parts 1 to 3).

## What was checked on 2026-12-21

| | AKS (`fawkes-dev-aks`) | k3s-lan |
|---|---|---|
| Volume `data-openbao-0` | 2 Gi, created 2026-12-01, class `default` | 2 Gi, created 2026-12-08, class `local-path` |
| PersistentVolume reclaim policy | **`Delete`**: deleting the claim deletes the disk | `Retain` |
| OpenBao paths under `secret/` | 35 | not counted |
| ExternalSecrets | 35, one per path, no orphan on either side | |
| Target Kubernetes Secrets | 35 of 35 exist, all `deletionPolicy: Retain` | |
| `roles-admin` | absent: `apply-openbao-roles.py` fails at login, nothing written | absent: same start date logic, not tried |

Every stored value therefore also lives in a Kubernetes Secret. 20 paths are generated (`scripts/store-secrets.sh`); 15 are
put in by hand (the `BY_HAND` set in `tests/unit/test_openbao_secrets.py`).

## Approach

1. **Keep the old volume.** AGENTS.md says never delete OpenBao's volume. The new storage is created beside it: the
   PersistentVolume is set to `Retain`, the claim is deleted (not the volume), and the StatefulSet makes a new claim and disk.
   The old volume stays, `Released`, as the rollback until the owner decides otherwise.
2. **Rebuild from the cluster.** `store-secrets.sh` already copies an existing Kubernetes Secret into an empty OpenBao path, and
   never overwrites (create-only). The 15 hand-put paths get the same treatment from a new script (batch 1).
3. **Prove no value changed.** Before the start, record a sha256 of every target Secret's data (hashes only, kept outside git).
   After the restore and one External Secrets refresh, the hashes must match.
4. **Rehearse on k3s-lan first.** Its volume is already `Retain`, and a failed `initialize` stops the server (see
   `docs/ai-sdlc/openbao/plan.md`), so the rehearsal is the proof the init blocks run on a fresh start.

Not chosen: a second OpenBao beside the first with a data migration (more moving parts for the same outcome); deleting the claim
with the AKS volume still on `Delete` (loses the only on-disk copy); the Azure Key Vault seal in the same change.

## Batches

| # | Change | Where | Gate |
|---|---|---|---|
| 1 | `scripts/restore-secrets-from-cluster.sh`: for each hand-put path, copy the Kubernetes Secret into OpenBao, create-only, all keys, `--dry-run`, refuses a context it was not given. Runbook section for the whole procedure. Tests first (bats, kubectl stubbed). | code PR | review |
| 2 | Rehearsal: the procedure below on k3s-lan | owner runs; agent prepares | owner |
| 3 | Run it on AKS in a window the owner picks | owner runs | owner, second reviewer informed |
| 4 | Put the per-environment stores back: add `environment-stores.yaml` to the kustomization, point the staging and prod `ghcr-pull` ExternalSecrets at `openbao-staging` and `openbao-prod`, drop `staging` and `prod` from the shared store's namespaces (#2601) | code PR | review |
| 5 | Record the old volumes and when each is removed (owner's call) | docs | owner |

## Procedure (per cluster; the runbook from batch 1 has the exact commands)

1. **Before.** `main` current. `make preflight FOR=test` green, saved. Every command checks its target context first (a write
   once went to the wrong cluster). No `put-secret.sh` or `store-secrets.sh` run during the window.
2. **Record.** Path names under `secret/` and the ExternalSecret keys (must match one to one). sha256 of each target Secret's
   data. Copy of Secret `openbao/openbao-unseal-key` held by the owner outside git; the Secret itself is never touched.
3. **Protect the volume.** Patch the PersistentVolume to `Retain` and read it back. On AKS this is the step that stops the disk
   from being deleted.
4. **Start fresh.** Delete the claim `data-openbao-0` with `--wait=false`, delete pod `openbao-0`. The claim finishes
   deleting, the StatefulSet makes a new one on a new disk, OpenBao unseals with the same static key and runs `initialize`.
   Check the volume name changed and the old PersistentVolume is `Released`, not gone.
5. **Check init.** `sys/seal-status` initialized and unsealed. `scripts/apply-openbao-roles.py --dry-run` then a real run
   logs in as `roles-admin`. The three roles exist.
6. **Restore.** `store-secrets.sh` (20 generated, copied from the cluster), then the batch 1 script (15 hand-put).
7. **Verify.** Path names equal the step 2 list. Force a refresh of every ExternalSecret; all Ready. The step 2 checksums
   still match. `make preflight FOR=test CLUSTER=<this one>` green.
8. **Rollback, while the old volume exists.** Delete the new claim, clear the old PersistentVolume's `claimRef`, create the
   claim `data-openbao-0` bound to it, restart the pod. OpenBao starts on the old data with the same unseal key.

## What can go wrong

| Risk | Handling |
|---|---|
| AKS volume is `Delete`: removing the claim removes the disk | Step 3 patches it to `Retain` and reads it back; the procedure stops if it does not say `Retain` |
| An `initialize` request fails and stops the server | Rehearsed on k3s-lan first; rollback is step 8 |
| A secret is rotated or written between the record and the start | No writes in the window; checksums in step 7 show any difference |
| The restore script writes the wrong value or the wrong key set | Create-only; copies all keys; `--dry-run` first; checksum comparison afterwards |
| A write goes to the other cluster | Each command names its context and stops if it is not the target |
| External Secrets sees an empty store and removes Secrets | All 35 targets are `deletionPolicy: Retain`; a failed read keeps the existing Secret. Confirmed in step 7 by the checksums |
| Secret sync is down for the minutes between steps 4 and 6 | Running pods keep their mounted or injected values; new rotations wait |
| The static seal key is lost | The Secret is never touched; a copy is held outside git (step 2) |

## Verification Strategy

- `bats tests/bats/unit/test_restore_secrets_from_cluster.bats` (kubectl stubbed): copies every key of a Secret, create-only
  (an existing path is kept), `--dry-run` writes nothing, a missing source Secret fails by name, an unexpected context is
  refused, no value is printed.
- Rehearsal on k3s-lan (batch 2): `roles-admin` login works and `apply-openbao-roles.py` applies cleanly; the three roles
  exist; path names and Secret checksums are unchanged; all ExternalSecrets Ready; preflight green; the rollback in step 8
  tried once if the owner agrees.
- AKS (batch 3): the same checks, plus the PersistentVolume read back as `Retain` before the claim is deleted, and
  `fawkes/cosign-signing-key` has a single version.
- After batch 4: `kubectl get clustersecretstore` shows `openbao`, `openbao-staging` and `openbao-prod` all Ready, the
  `openbao-secrets` app Healthy, and `make preflight FOR=test CLUSTER=all` exits 0.

Not verified yet: the init blocks on a fresh start as written today (the rehearsal is the proof); that the AKS StatefulSet
recreates the claim cleanly with the dynamic provisioner; the exact kubectl ordering in steps 4 and 8.

## Decisions for the owner

1. Approve keeping the old volumes (`Released`) as the rollback, and say how long, since AGENTS.md forbids deleting OpenBao's volume.
2. Pick the AKS window. Secret sync stops for a few minutes; nothing else is expected to.
3. Confirm that you run the mutating steps; the agent prepares the script, tests and runbook.
4. Say whether to try the rollback once during the k3s-lan rehearsal.
