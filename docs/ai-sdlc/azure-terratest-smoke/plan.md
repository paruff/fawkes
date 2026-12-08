# Plan: Azure storage, ingress/load balancer and AKS BDD features move to Terratest and live smoke tests

KL-19, paruff/fawkes#2710. Maintainer decision: cloud-provider specs move to Terratest; the issue adds that the AKS
scenarios can be cross-checked read-only against `fawkes-dev-aks`. The three features (52 scenarios) had steps that
searched files for words, plus scenarios that created PVCs, wrote data, took snapshots and deployed an echo server.

`infra/azure` cannot be planned offline (azurerm authenticates when it configures), so static claims are HCL reads in
Go and runtime claims are read-only smoke tests:

- `tests/terratest/azure_dns_backup_test.go` (CI, `...Validation`): the root and wildcard A records point at the
  ingress public IP in the Fawkes zone; the backup-failure alert watches the Recovery Services vault, the disk backup
  policy belongs to the Data Protection vault, and its two role assignments go to that vault's identity.
- `tests/smoke/test_aks.py`: managed identity, no service principal, RBAC with Entra ID and Azure RBAC, network plugin,
  policy and service CIDR equal to `infra/azure` defaults, system pool size and user-pool autoscaling, every node
  Ready. A drift check: a changed Terraform default fails it.
- `tests/smoke/test_ingress.py`: ingress-nginx Synced and Healthy, two ready controllers with anti-affinity, a PDB,
  a load balancer with an address and `Local` traffic policy, hidden server tokens, metrics, Let's Encrypt issuers Ready.
- `tests/smoke/test_azure_storage.py`: the three platform storage classes match the repo manifests, both backup
  vaults exist.

Found, not fixed (strict `xfail`s, paruff/fawkes#2854): AKS runs the local-development ingress profile (no HTTPS
redirect, HSTS, health-probe path, ServiceMonitor or HPA; `values-azure.yaml` is never used), and no
VolumeSnapshotClass exists on AKS although the CRD does.

Dropped, with reasons:
- Container Insights / Log Analytics: removed on purpose (ADR-038, cost review; comment in `infra/azure/main.tf`).
- ACR and Key Vault: the platform uses GHCR and OpenBao.
- PVC create/bind, read/write, RWX, expansion, snapshot and restore, performance, echo-server routing, certificate
  issuance: they mutate a shared cluster; smoke tests are read-only.
- InSpec, cost estimates, documentation scenarios: no InSpec in the repo; the rest only checked that words existed.
- DNS zone and records live: no zone is configured (`dns_zone_name` unset), so only the wiring is checked.

The three features and their step files are deleted with #2714 (size gate).

## Verification Strategy

- Smoke on `fawkes-dev-aks`: AKS 5 pass; ingress 7 pass, 2 xfail; storage 4 pass, 1 xfail. On `k3s-lan` the AKS and
  storage files skip; ingress Healthy once the reset settled.
- Red: changing the Terraform service CIDR or system pool count failed the AKS drift test; changing the premium disk
  SKU in the repo failed the storage-class test; restored.
- Go: see the PR for the Terratest run and mutations.
