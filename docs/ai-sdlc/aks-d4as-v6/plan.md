# Plan: move the dev cluster's nodes to D4as_v6, in place

Traces to the Beta cluster work (uFawkes/fawkes#2353) and issue
uFawkes/fawkes#3495. The cluster stays where it is: `fawkes-dev-aks`, resource
group `fawkes-dev-rg`, `westeurope`. AKS cannot change the VM size of an
existing pool, so the pools are **replaced one set at a time**: new
`Standard_D4as_v6` pools come up beside the old ones, the old ones are removed,
and nothing else about the cluster changes (API address, ingress IP, DNS, VNet,
state, managed disks).

Owner decision, 2026-12-22: stay in the current region and replace the node type
in place. A move to Spain Central was considered and is not part of this plan.

## Facts this plan rests on

Measured on `fawkes-dev-aks` on 2026-12-22, read-only:

- Two pools, both `Standard_D4ads_v6`, 50 pods per node, Kubernetes 1.37.1:
  `system` (1 node, autoscaling off) and `user` (3 nodes, autoscaling on).
- **No availability zones**: both pools have `availabilityZones: null`, the nodes
  carry zone `0`, and nothing is pinned to a zone. The new pools match that.
- CPU requested 2.0 to 2.9 of 3.86 vCPU per node but only 5 to 16% used; memory
  requested about 35%, used 45 to 58%. The size class and node count stay as
  they are.
- OpenBao's data is PVC `data-openbao-0` (2Gi, StorageClass `default`, an Azure
  managed disk, unzoned). Nothing in `platform/` needs a node-local disk, so a
  size without one is fine, and disks reattach to nodes in the same region.
- 11 PodDisruptionBudgets; each allows at least one disruption right now. Eight
  single-replica stateful workloads have no PDB and will restart once each:
  openbao, prometheus, alertmanager, loki, tempo, grafana, weaviate and the Argo
  CD application controller (reconciling pauses while it moves).
- `standardDav6Family` quota is 32 vCPUs in westeurope, 0 used; the overlap needs
  16. Regional vCPUs are 54, 16 used by the old pools, 32 during the overlap.

Pay-as-you-go list prices (Azure retail API, Linux, USD per hour; not a quote):
D4ads_v6 0.276 today, D4as_v6 0.220 in westeurope. Four nodes at 730 hours: about
$805 against $643 a month, about $162 saved. D4as_v6 is the cheapest current
4 vCPU / 16 GiB size with no local disk that this subscription can use; F4as_v6
costs more and B4as_v2 saves about 8% but is burstable.

## Steps

Each code PR is one step, under 400 lines, and edits this file's batch row.

| # | Step | Gate |
|---|------|------|
| 1 | Prove the rotation on a throwaway copy, as in `infra/terraform/spikes/aks-avm`: can the AVM module add pools beside the old ones, and can the default (system) pool be replaced? Record what the cluster resource does when the default pool's size or name changes. | Result recorded on #3495 |
| 2 | Add `D4as_v6` pools beside the old ones (a user pool of 3 and a system pool), with the old pools' labels, taints and `max_pods`. The old pools are untouched. Failing `terraform test` first. Pools `sysv6` and `userv6`, behind `next_node_pools_enabled` (off by default, on in `fawkes-dev.auto.tfvars`). | `terraform plan` shows only adds; second human reviewer |
| 3 | Apply by hand: CI skips `infra/azure` on a push (`terraform-plan.yml` says why: a CI apply would hand the cluster's admin role and API allow-list address to the runner), so the owner runs `terraform plan -out=tfplan` and `terraform apply tfplan` from a machine signed in with `az login`. The merge's green `CI-Gated Terraform Apply` run applies nothing. All applications stay Synced and Healthy with both sets of pools present. | Argo CD health, linked |
| 4 | Remove the old `D4ads_v6` pools in separate PRs: **4a** the `user` pool (`legacy_user_pool_enabled = false`), **4b** the default `system` pool: deleted with `az aks nodepool delete`, then `sysv6` becomes the default pool in Terraform (`legacy_system_pool_enabled = false`). **Before `terraform apply`, run `terraform state rm 'module.aks.module.nodepools["sysv6"].azapi_resource.this[0]' 'module.aks.module.nodepools["sysv6"].terraform_data.name_keeper'`**: without it the plan destroys `sysv6` (checked on a copy of the state, 2026-12-22). With it the plan updates the default pool in place and replaces its name keeper. AKS cordons and drains a deleted pool and respects PDBs. Run between `golden-path-verification` runs. | Human approval; every app Healthy afterwards |
| 5 | Verify: OpenBao unsealed and every ExternalSecret `SecretSynced`; `golden-path-verification` green. | Run linked on #3495 |

Do not change the VM size in place in tfvars: the plan replaces the pool in one
step, destroy first, and takes the platform down.

**User impact.** Besides the eight stateful workloads above, 34 other
single-replica workloads each go down for the minute or so they take to
reschedule; disks reattach, usually in one to two minutes. URLs do not change.
Limit it: drain stateless pods first, run between gate runs, and let AKS drain
one old node at a time.

Out of scope: arm64, changing the node count, memory-optimised sizes, reserved
instances or a Spot pool (the owner decides those separately), and any region
move.

## Risks

- **System pool rotation.** AKS needs one system pool at all times. Step 1
  exists to prove this before anything real is touched.
- **A PDB blocks the drain.** In run 51108982722 kyverno's PDB refused an
  eviction and stopped a pool delete for 30 minutes. Today every PDB allows a
  disruption, but step 4 checks this first and drains one node at a time.
- **OpenBao restarts.** Auto-unseal after a restart is not yet tested; step 5
  checks it. Its volume and `openbao/openbao-unseal-key` are never deleted.
- **Both sets of pools bill** between steps 3 and 4 (about $1,300 a month
  prorated). Keep it to days.
- Dev is also the Alpha/Beta proof environment; schedule between gate runs.

## Verification Strategy

- `terraform test` in `infra/azure`: the new pools use `Standard_D4as_v6`, match
  the old pools' labels, taints, zones (none) and `max_pods`; the subnet still
  holds every node.
- `terraform plan` for step 2 shows only adds; for step 4 only the old pools are
  destroyed and no other resource changes.
- After step 3 and again after step 4: every node `Ready` with 50 allocatable
  pods; all Argo CD applications Synced and Healthy.
- OpenBao: `openbao status` shows initialised and unsealed, and every
  ExternalSecret reports `SecretSynced`.
- `golden-path-verification` green after step 4, run linked on #3495.
- Cost: `az vm list-usage` shows `standardDav6Family` at 16 of 32 once the old
  pools are gone; the next month's bill is compared with the figures above.
