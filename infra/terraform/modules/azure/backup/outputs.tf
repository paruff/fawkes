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

output "recovery_vault_name" {
  description = "Name of the Recovery Services vault for backups"
  value       = azurerm_recovery_services_vault.aks_backup.name
}

output "recovery_vault_id" {
  description = "ID of the Recovery Services vault"
  value       = azurerm_recovery_services_vault.aks_backup.id
}

output "disk_backup_vault_name" {
  description = "Name of the Data Protection backup vault for disk backups"
  value       = azurerm_data_protection_backup_vault.disk_backup_vault.name
}

output "disk_backup_vault_id" {
  description = "ID of the Data Protection backup vault"
  value       = azurerm_data_protection_backup_vault.disk_backup_vault.id
}

output "backup_policy_id" {
  description = "ID of the daily backup policy"
  value       = azurerm_backup_policy_vm.daily_backup.id
}

output "disk_backup_policy_id" {
  description = "ID of the disk backup policy"
  value       = azurerm_data_protection_backup_policy_disk.disk_backup_policy.id
}

output "backup_staging_storage_account_name" {
  description = "Name of the backup staging storage account"
  value       = azurerm_storage_account.backup_staging.name
}

output "backup_staging_container_name" {
  description = "Name of the backup staging container"
  value       = azurerm_storage_container.backup_staging.name
}

output "backup_alerts_action_group_id" {
  description = "ID of the backup alerts action group"
  value       = azurerm_monitor_action_group.backup_alerts.id
}
