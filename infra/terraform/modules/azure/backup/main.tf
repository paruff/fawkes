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

# Backup for an AKS cluster: a Recovery Services vault with a daily VM policy, a
# Data Protection vault with a 4-hourly disk policy and its two role assignments,
# a failure alert and a staging storage account locked to one subnet.

terraform {
  required_version = ">= 1.6.0"

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "5.16.0"
    }
  }
}

resource "azurerm_recovery_services_vault" "aks_backup" {
  name                = "${var.name_prefix}-backup-vault"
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
  name                = "${var.name_prefix}-daily-backup-policy"
  resource_group_name = var.resource_group_name
  recovery_vault_name = azurerm_recovery_services_vault.aks_backup.name

  # Time zone for backup schedule
  timezone = var.timezone

  # Daily backup at specified time
  backup {
    frequency = "Daily"
    time      = var.daily_backup_time
  }

  # Retention policy for daily backups
  retention_daily {
    count = var.retention_daily
  }

  # Weekly retention
  retention_weekly {
    count    = var.retention_weekly
    weekdays = ["Sunday"]
  }

  # Monthly retention (optional, commented out by default)
  # retention_monthly {
  #   count    = 12
  #   weekdays = ["Sunday"]
  #   weeks    = ["First"]
  # }
}

# Disk snapshot backup policy for managed disks
resource "azurerm_data_protection_backup_policy_disk" "disk_backup_policy" {
  name     = "${var.name_prefix}-disk-backup-policy"
  vault_id = azurerm_data_protection_backup_vault.disk_backup_vault.id

  # Backup schedule - every 4 hours
  # Note: The date is a reference point for the recurring schedule (ISO 8601 format)
  # The schedule will repeat every 4 hours (PT4H) regardless of the start date
  backup_repeating_time_intervals = ["R/2023-05-01T00:00:00+00:00/PT4H"]

  # Retention rules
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
  name                = "${var.name_prefix}-disk-backup-vault"
  resource_group_name = var.resource_group_name
  location            = var.location
  datastore_type      = "VaultStore"
  redundancy          = var.storage_redundancy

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
  name                = "${var.name_prefix}-backup-alerts"
  resource_group_name = var.resource_group_name
  short_name          = "bkpalert"

  email_receiver {
    name          = "platform-team"
    email_address = var.alert_email
  }

  tags = var.tags
}

# Alert rule for backup failures
resource "azurerm_monitor_metric_alert" "backup_failure" {
  name                = "${var.name_prefix}-backup-failure-alert"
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

# Storage account for backup staging (optional, for certain backup scenarios)
resource "azurerm_storage_account" "backup_staging" {
  # Azure storage account names: 3-24 chars, lowercase alphanumeric only
  # Remove hyphens, underscores, and convert to lowercase, then truncate
  name                     = lower(substr(replace(replace("${var.name_prefix}bkpstg", "-", ""), "_", ""), 0, 24))
  resource_group_name      = var.resource_group_name
  location                 = var.location
  account_tier             = "Standard"
  account_replication_type = "LRS"

  network_rules {
    default_action             = "Deny"
    bypass                     = ["AzureServices"]
    virtual_network_subnet_ids = [var.staging_subnet_id]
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

# Platform backups (#3486): CloudNativePG (Barman Cloud Plugin) and OpenBao raft snapshots from both clusters, one
# private container each. Reachable from the AKS subnet and the LAN's public address only. Each cluster's setup creates
# its own ObjectStore pointing at its container, so the git-synced manifests stay the same on both clusters.
# Accepted (owner, #3559 question 1, 2026-12-23): Microsoft-managed keys, not customer-managed ones, and locally
# redundant storage. These are restore copies of data that also lives on each cluster.
# Accepted (owner, #3559 question 2, 2026-12-24): no storage logging for now. The account is reachable only from
# AKS and the LAN, and soft delete keeps a week of history. Add a diagnostic setting once the platform has a Log
# Analytics workspace for other reasons.
#trivy:ignore:AVD-AZU-0060
#trivy:ignore:AVD-AZU-0058
#trivy:ignore:AVD-AZU-0057
resource "azurerm_storage_account" "platform_backups" {
  name                              = lower(substr(replace(replace("${var.name_prefix}pltbkp", "-", ""), "_", ""), 0, 24))
  resource_group_name               = var.resource_group_name
  location                          = var.location
  account_tier                      = "Standard"
  account_replication_type          = "LRS"
  min_tls_version                   = "TLS1_2"
  allow_nested_items_to_be_public   = false
  infrastructure_encryption_enabled = true

  blob_properties {
    # A deleted or overwritten backup file stays recoverable for a week.
    delete_retention_policy {
      days = 7
    }
    container_delete_retention_policy {
      days = 7
    }
  }

  network_rules {
    default_action             = "Deny"
    bypass                     = ["AzureServices"]
    virtual_network_subnet_ids = [var.staging_subnet_id]
    ip_rules                   = var.backup_allowed_ips
  }

  tags = merge(var.tags, {
    component = "backup"
    purpose   = "platform-backups"
  })
}

resource "azurerm_storage_container" "platform_backups_aks" {
  name                  = "aks"
  storage_account_id    = azurerm_storage_account.platform_backups.id
  container_access_type = "private"
}

resource "azurerm_storage_container" "platform_backups_k3s_lan" {
  name                  = "k3s-lan"
  storage_account_id    = azurerm_storage_account.platform_backups.id
  container_access_type = "private"
}
