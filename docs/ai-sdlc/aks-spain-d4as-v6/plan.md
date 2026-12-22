# Plan: move the dev cluster to D4as_v6 in Spain Central

Traces to the Beta cluster work (uFawkes/fawkes#2353) and issue
uFawkes/fawkes#3495. Changing `location` replaces the resource group and
changing the VM size replaces the node pools, so this is a **new cluster built
beside `fawkes-dev-aks`**, not an in-place change. The old cluster keeps running
until the new one is verified.

## Facts this plan rests on

Measured on `fawkes-dev-aks` on 2026-12-22, read-only:

- Four nodes (`Standard_D4ads_v6`, 4 vCPU, 16 GiB), 50 pods each, 22 to 37 running.
- CPU requested 2.0 to 2.9 of 3.86 vCPU per node; memory requested about 5 of
  14.5 GiB. CPU is the tighter limit. Node count and class stay as they are.
- OpenBao's data is PVC `data-openbao-0` (2Gi, StorageClass `default`, an Azure
  managed disk). Nothing in `platform/` needs a node-local disk.
- `standardDav6Family` quota is 32 vCPUs in spaincentral and westeurope, 0 used.

Pay-as-you-go list prices (Azure retail API, Linux, USD per hour; not a quote):
D4as_v6 0.213 in spaincentral, D4ads_v6 0.276 in westeurope. Four nodes at
730 hours: about $620 a month against about $805.

Ping from the owner's Mac to westeurope is about 47 to 50 ms (TCP connect).
Spain Central is not measured; the plan does not depend on it.

## Steps

Each code PR is one step, under 400 lines, and edits this file's batch row.

| # | Step | Gate |
|---|------|------|
| 0 | Run 8 of `verify-release-cluster.yml` is green (#2353). | Run linked on #2353 |
| 1 | Spain values: a tfvars for `spaincentral`, both pools `Standard_D4as_v6`, a new resource group, cluster name and state key. The old state is not touched. Failing `terraform test` first. | `terraform test`; `terraform plan` is create-only |
| 2 | Pipeline identity gets Contributor on the new resource group. | Human approval (RBAC) |
| 3 | CI-gated apply builds the cluster; Argo CD reconciles the same Git. | Every app Synced and Healthy |
| 4 | OpenBao and cosign key move: snapshot the volume and the unseal-key Secret, restore into Spain, or re-seed with `scripts/store-secrets.sh` and `scripts/put-secret.sh`. Restore is tested in Spain before cutover. | Restore test recorded on #3495 |
| 5 | Cutover: DNS, ingress address, Backstage and any hardcoded westeurope hostnames. | `golden-path-verification` green on Spain |
| 6 | Bake for a week, then destroy `fawkes-dev-aks` through a reviewed Terraform change. | Human approval (destroy) |

Out of scope: arm64 (7 of 96 running images are amd64-only; separate project),
changing node count, memory-optimised sizes.

## Risks

- **OpenBao.** Its stored values live nowhere else. The volume and
  `openbao/openbao-unseal-key` are never deleted; step 4 gates the cutover.
- **Both clusters bill during the overlap**, about $1,425 a month for four
  nodes each. Keep the bake short.
- **Authorized IP ranges and endpoints change** with the new API server.
- Dev is also the Alpha/Beta proof environment; cut over between gate runs.

## Verification Strategy

- `terraform test` in `infra/azure`: the Spain values select `spaincentral` and
  `Standard_D4as_v6` for the system and user pools; the subnet still holds every
  node at 50 pods.
- `terraform plan` against empty state for the new key: only creates, no destroy
  and no change to `azure/terraform.tfstate`.
- After apply: every node `Ready` with 50 allocatable pods; all Argo CD apps
  Synced and Healthy; `golden-path-verification` green against Spain, run linked
  on #3495.
- OpenBao: after restore in Spain, `openbao status` shows initialised and
  unsealed, and every ExternalSecret reports `SecretSynced`.
- Cost: `az vm list-usage` shows `standardDav6Family` at 16 of 32, and the first
  month's bill is compared with the figures above.
