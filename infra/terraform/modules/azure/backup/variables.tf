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

variable "name_prefix" {
  description = "Prefix for every backup resource name, usually the cluster name"
  type        = string
}

variable "location" {
  description = "Azure region for the vaults and the staging account"
  type        = string
}

variable "resource_group_name" {
  description = "Name of the resource group that holds the backup resources"
  type        = string
}

variable "resource_group_id" {
  description = "ID of the resource group whose disks the disk backup vault may read and snapshot"
  type        = string
}

variable "staging_subnet_id" {
  description = "ID of the subnet allowed through the staging account's network rules (needs the Microsoft.Storage endpoint)"
  type        = string
}

variable "backup_allowed_ips" {
  description = "Public IPv4 addresses allowed into the platform backups account besides the AKS subnet: the LAN's, for k3s-lan (#3486). Bare addresses, no /32."
  type        = list(string)

  validation {
    condition     = alltrue([for ip in var.backup_allowed_ips : can(regex("^\\d+\\.\\d+\\.\\d+\\.\\d+$", ip))])
    error_message = "backup_allowed_ips takes bare IPv4 addresses; Azure storage refuses /31 and /32 ranges."
  }
}

variable "timezone" {
  description = "Timezone for the daily VM backup schedule (e.g., UTC, Eastern Standard Time)"
  type        = string
  default     = "UTC"
}

variable "daily_backup_time" {
  description = "Time of day to run daily VM backups (24-hour format, e.g., 02:00)"
  type        = string
  default     = "02:00"
}

variable "retention_daily" {
  description = "Number of daily VM backups to retain"
  type        = number
  default     = 7
}

variable "retention_weekly" {
  description = "Number of weekly VM backups to retain"
  type        = number
  default     = 4
}

variable "storage_redundancy" {
  description = "Storage redundancy for the disk backup vault (LocallyRedundant or GeoRedundant)"
  type        = string
  default     = "LocallyRedundant"

  validation {
    condition     = contains(["LocallyRedundant", "GeoRedundant"], var.storage_redundancy)
    error_message = "storage_redundancy must be either 'LocallyRedundant' or 'GeoRedundant'."
  }
}

variable "alert_email" {
  description = "Email address for backup failure alerts"
  type        = string
  sensitive   = true
}

variable "tags" {
  description = "Tags to apply to the backup resources"
  type        = map(string)
  default     = {}
}
