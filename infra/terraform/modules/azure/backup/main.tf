# Copyright (c) 2025  Philip Ruff
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
# EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
# MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
# IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM,
# DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR
# OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE
# OR OTHER DEALINGS IN THE SOFTWARE.

# Copyright (c) 2025  Philip Ruff
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
# EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
# MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
# IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM,
# DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR
# OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE
# OF THE SOFTWARE OR OTHER DEALINGS IN THE SOFTWARE.

terraform {
  required_version = ">= 1.6.0"

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "5.14.0"
    }
    random = {
      source  = "hashicorp/random"
      version = "3.9.1"
    }
  }
}

# Recovery Services Vault for backup storage
resource "azurerm_recovery_services_vault" "aks_backup" {
  name                = "${var.cluster_name}-backup-vault"
  location            = var.location
  resource_group_name = var.resource_group_name
  sku                 = "Standard"

  tags = merge(var.tags, {
    component = "backup"
    purpose   = "persistent-volume-backup"
  })
}

# Backup policy for daily backups with retention
resource "azurerm_backup_policy_vm" "daily_backup" {
  name                = "${var.cluster_name}-daily-backup-policy"
  resource_group_name = var.resource_group_name
  recovery_vault_name = azurerm_recovery_services_vault.aks_backup.name

  timezone = var.backup_timezone

  backup {
    frequency = "Daily"
    time      = var.backup_time
  }

  retention_daily {
    count = var.backup_retention_daily
  }

  retention_weekly {
    count    = var.backup_retention_weekly
    weekdays = ["Sunday"]
  }
}

# Disk snapshot backup policy for managed disks
resource "azurerm_data_protection_backup_policy_disk" "disk_backup_policy" {
  name     = "${var.cluster_name}-disk-backup-policy"
  vault_id = azurerm_data_protection_backup_vault.disk_backup_vault.id

  backup_repeating_time_intervals = ["R/2023-05-01T00:00:00+00:00/PT4H"]

  default_retention_duration = "P7D"

  retention_rule {
    name     = "Daily"
    duration = "P7D"
    priority = 25
    criteria {
      absolute_criteria = "FirstOfDay"
    }
  }

  retention_rule {
    name     = "Weekly"
    duration = "P4W"
    priority = 20
    criteria {
      absolute_criteria = "FirstOfWeek"
    }
  }
}

# Data Protection Backup Vault for disk backups
resource "azurerm_data_protection_backup_vault" "disk_backup_vault" {
  name                = "${var.cluster_name}-disk-backup-vault"
  resource_group_name = var.resource_group_name
  location            = var.location
  datastore_type      = "VaultStore"
  redundancy          = var.backup_storage_redundancy

  identity {
    type = "SystemAssigned"
  }

  tags = merge(var.tags, {
    component = "backup"
    purpose   = "disk-snapshot-backup"
  })
}

# Role assignment for backup vault to read disks
resource "azurerm_role_assignment" "backup_vault_disk_reader" {
  scope                = var.resource_group_id
  role_definition_name = "Disk Backup Reader"
  principal_id         = azurerm_data_protection_backup_vault.disk_backup_vault.identity[0].principal_id
}

# Role assignment for backup vault to create snapshots
resource "azurerm_role_assignment" "backup_vault_disk_snapshot" {
  scope                = var.resource_group_id
  role_definition_name = "Disk Snapshot Contributor"
  principal_id         = azurerm_data_protection_backup_vault.disk_backup_vault.identity[0].principal_id
}

# Action Group for backup alerts
resource "azurerm_monitor_action_group" "backup_alerts" {
  name                = "${var.cluster_name}-backup-alerts"
  resource_group_name = var.resource_group_name
  short_name          = "bkpalert"

  email_receiver {
    name          = "platform-team"
    email_address = var.backup_alert_email
  }

  tags = var.tags
}

# Alert rule for backup failures
resource "azurerm_monitor_metric_alert" "backup_failure" {
  name                = "${var.cluster_name}-backup-failure-alert"
  resource_group_name = var.resource_group_name
  scopes              = [azurerm_recovery_services_vault.aks_backup.id]
  description         = "Alert when backup jobs fail"
  severity            = 1
  frequency           = "PT5M"
  window_size         = "PT15M"

  criteria {
    metric_namespace = "Microsoft.RecoveryServices/vaults"
    metric_name      = "BackupHealthEvent"
    aggregation      = "Count"
    operator         = "GreaterThan"
    threshold        = 0

    dimension {
      name     = "HealthStatus"
      operator = "Include"
      values   = ["Failed"]
    }
  }

  action {
    action_group_id = azurerm_monitor_action_group.backup_alerts.id
  }

  tags = var.tags
}

# Storage account for backup staging
resource "azurerm_storage_account" "backup_staging" {
  name                     = lower(substr(replace(replace("${var.cluster_name}bkpstg", "-", ""), "_", ""), 0, 24))
  resource_group_name      = var.resource_group_name
  location                 = var.location
  account_tier             = "Standard"
  account_replication_type = "LRS"

  network_rules {
    default_action             = "Deny"
    bypass                     = ["AzureServices"]
    virtual_network_subnet_ids = [var.aks_subnet_id]
  }

  tags = merge(var.tags, {
    component = "backup"
    purpose   = "backup-staging"
  })
}

# Container for backup staging
resource "azurerm_storage_container" "backup_staging" {
  name                  = "backup-staging"
  storage_account_id    = azurerm_storage_account.backup_staging.id
  container_access_type = "private"
}
