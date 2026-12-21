# Azure Terraform Modules

Terraform modules for Fawkes on Azure. `infra/azure/` (the live `fawkes-dev-aks` cluster) uses
`resource-group`, `network`, `backup` and `dns` from here, and Microsoft's Azure Verified Module
for the cluster itself.

## Modules

| Module | Used by `infra/azure` | What it creates |
| ------ | --------------------- | --------------- |
| `resource-group` | yes | The resource group |
| `network` | yes | VNet and the AKS subnet (with optional service endpoints) |
| `backup` | yes | Recovery Services and Data Protection vaults, policies, alerts, staging storage |
| `dns` | when `dns_zone_name` is set | DNS zone and ingress records |
| `database` | no | Azure Database for PostgreSQL or MySQL |
| `storage` | no | Storage account and containers |

The AKS cluster and its node pools come from
[`Azure/avm-res-containerservice-managedcluster`](https://registry.terraform.io/modules/Azure/avm-res-containerservice-managedcluster/azurerm)
0.11.0, called in `infra/azure/main.tf` (KL-04, #2689). The old `aks`, `vnet` and
`kubernetes-cluster` modules were removed on 2026-12-21; nothing used them. Code pinned to an
older tag (for example `ref=v0.3.167`) still finds them there.

### Database (Azure Database for PostgreSQL/MySQL)

**Path:** `./database/`

Flexible server module supporting:

- PostgreSQL (versions 11-16)
- MySQL (versions 5.7, 8.0.21)
- High availability (Zone Redundant or Same Zone)
- Automated backups with geo-redundancy
- Encryption at rest
- Private endpoint support
- Parameter configuration
- Azure Monitor integration with alerts

**Usage:**

```hcl
module "database" {
  source = "./modules/azure/database"

  server_name         = "my-db-server"
  location            = "East US"
  resource_group_name = "my-rg"

  engine         = "postgresql"
  engine_version = "15"
  sku_name       = "GP_Standard_D2s_v3"

  high_availability_mode = "ZoneRedundant"
  backup_retention_days  = 14

  enable_diagnostic_settings = true
  log_analytics_workspace_id = azurerm_log_analytics_workspace.main.id

  tags = {
    Environment = "production"
  }
}
```

### Storage (Azure Storage Account)

**Path:** `./storage/`

Storage account module with:

- Blob container management
- Versioning and soft delete
- Lifecycle management policies
- Network rules and private endpoints
- CORS configuration
- Customer-managed encryption keys support
- Azure Monitor integration
- Capacity and availability alerts

**Usage:**

```hcl
module "storage" {
  source = "./modules/azure/storage"

  storage_account_name = "mystorageaccount"
  location             = "East US"
  resource_group_name  = "my-rg"

  replication_type = "GRS"

  enable_versioning           = true
  blob_soft_delete_retention_days = 7

  containers = {
    documents = {
      access_type = "private"
    }
  }

  lifecycle_rules = [
    {
      name    = "move-to-cool"
      enabled = true
      base_blob = {
        tier_to_cool_after_days = 30
      }
    }
  ]

  tags = {
    Environment = "production"
  }
}
```

## Design principles

### Security

- Encryption at rest by default
- HTTPS-only traffic
- Minimum TLS 1.2
- Private endpoints support
- Network isolation with NSGs
- Managed identities over access keys
- Least privilege access

### Cost

- Auto-tagging with "Cost" tags
- Auto-scaling capabilities
- Lifecycle policies for storage
- Resource right-sizing options
- Zone-redundant vs. single-zone options

## Examples

`./examples/database` and `./examples/storage` show the two optional modules;
`./examples/adopter/` holds the adopter starting points.

```bash
cd examples/database
terraform init
terraform plan
```

## Testing

- `infra/azure/tests/*.tftest.hcl`: `terraform test` against the live root with mock providers.
- `tests/terratest/azure_new_modules_test.go`: validates `database`, `storage` and their examples.
- `tests/terratest/azure_dns_backup_test.go`: validates the `backup` and `dns` wiring.

```bash
cd tests/terratest
go test -v -run TestAzure
```

Static analysis: `tflint` in a module folder, and `trivy config .` here.
