# Plan: move the dev cluster to D4as_v6

Traces to the Beta cluster work (uFawkes/fawkes#2353) and issue
uFawkes/fawkes#3495. AKS cannot change the VM size of an existing pool, so the
pools are replaced. **The destination is Spain Central** (owner decision,
2026-12-22: measured from Lisbon, quicker and a bit cheaper; the date is open).
Option A builds that. Option B replaces the pools in West Europe in place and is
worth doing only if Spain is months away, because doing both swaps the pools twice.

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

Ping from the owner's Mac to westeurope is about 47 to 50 ms (TCP connect). The
owner measured Spain Central from Lisbon and reports it is quicker; the figure
is not recorded here.

## Option A (target): new cluster in Spain Central

Saves about $185 a month. A new cluster beside `fawkes-dev-aks` (new resource
group, cluster name and state key), then a cutover and a destroy after a bake.

| # | Step | Gate |
|---|------|------|
| 0 | Run 8 of `verify-release-cluster.yml` is green (#2353): releases build in Spain. | Run linked on #2353 |
| 1 | Spain values: a tfvars for `spaincentral`, both pools `Standard_D4as_v6`, new resource group, cluster name and state key. The old state is untouched. Failing `terraform test` first. | `terraform plan` is create-only; second human reviewer |
| 2 | Pipeline identity gets Contributor on the new resource group. | Human approval (RBAC) |
| 3 | CI-gated apply builds the cluster; Argo CD reconciles the same Git. | Every app Synced and Healthy |
| 4 | Move OpenBao and the cosign key: managed disks do not cross regions, so snapshot and restore, or re-seed with `scripts/store-secrets.sh` and `scripts/put-secret.sh`. Restore is tested in Spain first. **Never delete `openbao/openbao-unseal-key` or OpenBao's volume.** | Restore test recorded on #3495 |
| 5 | Cutover: DNS, ingress address, Backstage and any hardcoded westeurope hostnames. | `golden-path-verification` green on Spain, run linked |
| 6 | Bake for a week, then destroy `fawkes-dev-aks` through a reviewed Terraform change. | Human approval (destroy) |

Both clusters bill during the bake (about $1,425 a month); keep it short.

## Option B (interim, only if Spain is months away): D4as_v6 in West Europe

Saves about $162 a month with no data move: the resource group, VNet, API
address, ingress IP, DNS, state and disks do not change. Add `D4as_v6` pools
beside the old ones (user pool 3, plus a replacement system pool), apply, check
every app is Healthy, then remove the old pools in a separate PR; AKS drains a
deleted pool and respects PDBs (check on a throwaway copy as in
`infra/terraform/spikes/aks-avm`, including whether the pools use zones). Do not
change the VM size in place in tfvars: the plan destroys the pool first and takes
the platform down. User impact: the 42 single-replica workloads each go down for
the minute or so they take to reschedule; only 11 PDBs protect them.

Out of scope for both: arm64 (7 of 96 running images are amd64-only; separate
project), changing node count, memory-optimised sizes.

## Risks

- **OpenBao data.** Its stored values live nowhere else; step 4 gates the cutover.
- **Authorized IP ranges and endpoints change** with the new API server.
- Option B only: AKS needs one system pool at all times, so rotating it must be
  proven on a throwaway copy first.
- Dev is also the Alpha/Beta proof environment; schedule between gate runs.

## Verification Strategy

- `terraform test` in `infra/azure`: the Spain values select `spaincentral` and
  `Standard_D4as_v6` for the system and user pools, with the old labels and
  `max_pods`; the subnet still holds every node.
- `terraform plan` against empty state for the new key: only creates, no destroy,
  and no change to `azure/terraform.tfstate`.
- After step 3: every node `Ready` with 50 allocatable pods; all Argo CD apps
  Synced and Healthy.
- OpenBao: `openbao status` shows initialised and unsealed, and every
  ExternalSecret reports `SecretSynced`.
- `golden-path-verification` green against Spain after step 5, run linked on #3495.
- Cost: `az vm list-usage` shows `standardDav6Family` at 16 of 32 once the old
  cluster is gone; the next month's bill is compared with the figures above.
