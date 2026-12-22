# Plan: move the dev cluster to D4as_v6

Traces to the Beta cluster work (uFawkes/fawkes#2353) and issue
uFawkes/fawkes#3495. AKS cannot change the VM size of an existing pool, so the
pools are replaced. Two ways to do it; **Option A is recommended** and is the
only one this plan schedules. Option B stays here so the choice is recorded.

## Facts this plan rests on

Measured on `fawkes-dev-aks` on 2026-12-22, read-only:

- Four nodes (`Standard_D4ads_v6`, 4 vCPU, 16 GiB), 50 pods each, 22 to 37 running.
- CPU requested 2.0 to 2.9 of 3.86 vCPU per node; memory requested about 5 of
  14.5 GiB. CPU is the tighter limit. Node count and class stay as they are.
- OpenBao's data is PVC `data-openbao-0` (2Gi, StorageClass `default`, an Azure
  managed disk). Nothing in `platform/` needs a node-local disk.
- 11 PodDisruptionBudgets; 42 single-replica Deployments and StatefulSets.
- `standardDav6Family` quota is 32 vCPUs in spaincentral and westeurope, 0 used.

Pay-as-you-go list prices (Azure retail API, Linux, USD per hour; not a quote):
D4ads_v6 0.276 in westeurope (today), D4as_v6 0.220 in westeurope and 0.213 in
spaincentral. Four nodes at 730 hours: about $805, $643 and $620 a month.

Ping from the owner's Mac to westeurope is about 47 to 50 ms (TCP connect).
Spain Central is not measured; neither option depends on it.

## Option A (recommended): D4as_v6 in West Europe, pools replaced in place

Saves about $162 a month. The resource group, VNet, API address, ingress IP,
DNS, state and managed disks do not change, so there is no data move.

| # | Step | Gate |
|---|------|------|
| 0 | Run 8 of `verify-release-cluster.yml` is green (#2353). | Run linked on #2353 |
| 1 | Prove the system pool can be rotated with the AVM module on a throwaway copy, as in `infra/terraform/spikes/aks-avm`. Check whether the pools use availability zones; the new pools must match. | Spike result recorded on #3495 |
| 2 | Add `D4as_v6` pools beside the old ones (user pool 3, plus a replacement system pool). The old pools are untouched. Failing `terraform test` first. | `terraform plan` shows only adds; second human reviewer |
| 3 | CI-gated apply. Every app stays Synced and Healthy with both sets of pools present. | Argo CD health, linked |
| 4 | Remove the old `D4ads_v6` pools in a separate PR. AKS cordons and drains deleted pools and respects PDBs (check on the spike). Run between `golden-path-verification` runs. | Human approval; every app Healthy afterwards |
| 5 | Verify: OpenBao unsealed and every ExternalSecret `SecretSynced`; `golden-path-verification` green. | Run linked on #3495 |

Do not change the VM size in place in tfvars: the plan replaces the pool in one
step, destroy first, which takes the platform down.

**User impact.** 42 single-replica workloads each go down for the minute or so
they take to reschedule; stateful pods wait for their disk to reattach, usually
one to two minutes. Only 11 PDBs protect them. Nothing changes for users' URLs.
Limit it by running between gate runs, and by draining stateless pods first.

## Option B: new cluster in Spain Central

Saves about $185 a month, $23 more than A, at a much higher risk. A new cluster
beside `fawkes-dev-aks` (new resource group, cluster name and state key), then a
cutover and a destroy after a bake period. Worth it only if Spain is wanted for
latency or data residency, neither of which is measured. Extra steps against A:

- Contributor for the pipeline identity on the new resource group (RBAC; human).
- Move OpenBao and the cosign key: managed disks do not cross regions, so
  snapshot and restore, or re-seed with `scripts/store-secrets.sh` and
  `scripts/put-secret.sh`. Restore is tested in Spain before cutover.
  **Never delete `openbao/openbao-unseal-key` or OpenBao's volume.**
- Cutover of DNS, the ingress address, Backstage and any hardcoded westeurope
  hostnames; both clusters bill (about $1,425 a month) for a week or more.

Out of scope for both: arm64 (7 of 96 running images are amd64-only; separate
project), changing node count, memory-optimised sizes.

## Risks

- **System pool rotation.** AKS needs one system pool at all times. Step 1 exists
  to prove this before anything real is touched.
- **Single-replica workloads and OpenBao restart.** Auto-unseal after a restart
  is not yet tested; step 5 checks it.
- **Both pool sets bill** between steps 3 and 4. Keep it to days.
- Dev is also the Alpha/Beta proof environment; schedule between gate runs.

## Verification Strategy

- `terraform test` in `infra/azure`: the new pools use `Standard_D4as_v6`, match
  the old pools' zones, labels and `max_pods`; the subnet still holds every node.
- `terraform plan` for step 2 shows only adds; for step 4 only the old pools are
  destroyed and no other resource changes.
- After step 3 and again after step 4: every node `Ready` with 50 allocatable
  pods; all Argo CD apps Synced and Healthy.
- OpenBao: `openbao status` shows initialised and unsealed, and every
  ExternalSecret reports `SecretSynced`.
- `golden-path-verification` green after step 4, run linked on #3495.
- Cost: `az vm list-usage` shows `standardDav6Family` at 16 of 32 once the old
  pools are gone; the next month's bill is compared with the figures above.
