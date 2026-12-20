# The resource group and network come from the shared modules (KL-04 slice 2),
# with the live cluster's names, so the moved blocks in main.tf plan no changes.
# Run: terraform init -backend=false && terraform test

mock_provider "azurerm" {
  mock_data "azurerm_client_config" {
    defaults = {
      object_id       = "00000000-0000-0000-0000-000000000001"
      tenant_id       = "00000000-0000-0000-0000-000000000002"
      subscription_id = "00000000-0000-0000-0000-000000000003"
    }
  }
}
mock_provider "local" {}
mock_provider "azapi" {}
mock_provider "random" {}
mock_provider "http" {
  mock_data "http" {
    defaults = { response_body = "203.0.113.7" }
  }
}

variables {
  backup_alert_email = "alerts@fawkes.dev"
}

run "resource_group_and_network_come_from_the_modules" {
  command = plan

  assert {
    condition     = module.resource_group.name == "fawkes-dev-rg" && module.resource_group.location == "westeurope"
    error_message = "the resource group must keep the live name and region, or the plan replaces it"
  }

  assert {
    condition     = module.network.vnet_name == "fawkes-dev-aks-vnet" && one(module.network.address_space) == "10.0.0.0/16"
    error_message = "the VNet must keep the live name and address space"
  }

  assert {
    condition     = module.network.subnet_name == "fawkes-dev-aks-aks-subnet" && one(module.network.subnet_address_prefixes) == "10.0.4.0/22"
    error_message = "the AKS subnet must keep the live name and prefix"
  }

  assert {
    condition     = module.network.subnet_service_endpoints == ["Microsoft.Storage"]
    error_message = "the subnet needs the Storage endpoint, or the backup staging account's network rule fails"
  }
}

run "backup_comes_from_its_module" {
  command = plan

  assert {
    condition     = module.backup.recovery_vault_name == "fawkes-dev-aks-backup-vault" && module.backup.disk_backup_vault_name == "fawkes-dev-aks-disk-backup-vault"
    error_message = "the backup vaults must keep the live names, or the plan replaces them and their recovery points"
  }

  assert {
    condition     = module.backup.staging_storage_account_name == "fawkesdevaksbkpstg"
    error_message = "the staging account must keep the live name"
  }
}

run "dns_is_off_by_default" {
  command = plan

  assert {
    condition     = length(module.dns) == 0
    error_message = "the live cluster has no DNS zone; the default plan must create none"
  }
}

run "dns_zone_comes_from_its_module_when_named" {
  command = plan

  variables {
    dns_zone_name = "fawkes.example.org"
  }

  assert {
    condition     = module.dns[0].zone_name == "fawkes.example.org"
    error_message = "a named zone must come from the dns module"
  }
}
