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

variable "cluster_name" {
  description = "Name of the AKS cluster (used as prefix for backup resources)"
  type        = string
}

variable "location" {
  description = "Azure region for the backup resources"
  type        = string
}

variable "resource_group_name" {
  description = "Name of the resource group"
  type        = string
}

variable "resource_group_id" {
  description = "ID of the resource group (for role assignments)"
  type        = string
}

variable "aks_subnet_id" {
  description = "ID of the AKS subnet (for backup staging storage network rules)"
  type        = string
}

variable "backup_timezone" {
  description = "Timezone for backup schedule (e.g., UTC, Eastern Standard Time)"
  type        = string
  default     = "UTC"
}

variable "backup_time" {
  description = "Time of day to run daily backups (24-hour format, e.g., 02:00)"
  type        = string
  default     = "02:00"
}

variable "backup_retention_daily" {
  description = "Number of daily backups to retain"
  type        = number
  default     = 7
}

variable "backup_retention_weekly" {
  description = "Number of weekly backups to retain"
  type        = number
  default     = 4
}

variable "backup_storage_redundancy" {
  description = "Storage redundancy for backup vault (LocallyRedundant or GeoRedundant)"
  type        = string
  default     = "LocallyRedundant"

  validation {
    condition     = contains(["LocallyRedundant", "GeoRedundant"], var.backup_storage_redundancy)
    error_message = "backup_storage_redundancy must be either 'LocallyRedundant' or 'GeoRedundant'."
  }
}

variable "backup_alert_email" {
  description = "Email address for backup failure alerts"
  type        = string

  validation {
    condition     = can(regex("^[^@ ]+@[^@ ]+$", var.backup_alert_email)) && !endswith(var.backup_alert_email, "@example.com")
    error_message = "backup_alert_email must be a real address that someone reads."
  }
}

variable "tags" {
  description = "Tags to apply to all backup resources"
  type        = map(string)
  default     = {}
}
