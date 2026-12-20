# Azure backup module

Backup for an AKS cluster's persistent storage:

- a Recovery Services vault with a daily VM backup policy and a failure alert,
- a Data Protection vault (system-assigned identity) with a 4-hourly disk backup policy, plus
  Disk Backup Reader and Disk Snapshot Contributor on the cluster's resource group,
- a staging storage account and private container, reachable only from one subnet.

Used by `infra/azure` (KL-04 slice 4).

## Usage

```hcl
module "backup" {
  source = "../terraform/modules/azure/backup"

  name_prefix         = "fawkes-dev-aks"
  location            = "westeurope"
  resource_group_name = "fawkes-dev-rg"
  resource_group_id   = module.resource_group.id
  staging_subnet_id   = module.network.subnet_id # needs the Microsoft.Storage endpoint
  alert_email         = var.backup_alert_email
}
```

Inputs and outputs are described in `variables.tf` and `outputs.tf`.
