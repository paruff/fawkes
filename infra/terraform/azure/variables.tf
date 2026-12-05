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

# This file duplicates the variables from infra/azure/variables.tf
# to make this root module self-contained. When this module replaces
# infra/azure/, these variables will be the canonical source.

variable "subscription_id" {
  description = "Azure subscription ID (optional; defaults to Azure CLI context if not set)"
  type        = string
  default     = null
}

variable "tenant_id" {
  description = "Azure tenant ID (optional; defaults to Azure CLI context if not set)"
  type        = string
  default     = null
}

variable "location" {
  description = "Azure region for the AKS resource group and cluster"
  type        = string
  default     = "eastus2"
}

variable "resource_group_name" {
  description = "Name of the Azure Resource Group to create/use for AKS"
  type        = string
  default     = "fawkes-rg"
}

variable "cluster_name" {
  description = "AKS cluster name"
  type        = string
  default     = "fawkes-aks"
}

variable "kubernetes_version" {
  description = "Kubernetes patch version for the AKS control plane and node pools"
  type        = string
  default     = "1.37.1"
  nullable    = false

  validation {
    condition     = can(regex("^1\\.[0-9]{2}\\.[0-9]+$", var.kubernetes_version))
    error_message = "Kubernetes version must be an exact patch version (format: 1.37.1)."
  }
}

variable "environment" {
  description = "Environment name (dev, stage, prod)"
  type        = string
  default     = "dev"
}

# Network configuration
variable "vnet_address_space" {
  description = "Address space for the virtual network"
  type        = string
  default     = "10.0.0.0/16"
}

variable "aks_subnet_address_prefix" {
  description = "Address prefix for the AKS subnet"
  type        = string
  default     = "10.0.4.0/22"
}

variable "service_cidr" {
  description = "Service CIDR for Kubernetes services"
  type        = string
  default     = "10.1.0.0/16"
}

variable "dns_service_ip" {
  description = "DNS service IP (must be within service_cidr)"
  type        = string
  default     = "10.1.0.10"
}

variable "network_policy" {
  description = "Network policy to use (azure, calico, or none)"
  type        = string
  default     = "azure"
}

# System node pool configuration
variable "system_node_pool_vm_size" {
  description = "VM size for the system node pool (choose an allowed, economical SKU)"
  type        = string
  default     = "Standard_D4ads_v6"
}

variable "system_node_pool_count" {
  description = "Number of nodes in the system node pool"
  type        = number
  default     = 1
}

# User node pool configuration
variable "user_node_pool_vm_size" {
  description = "VM size for the user node pool (choose an allowed, economical SKU)"
  type        = string
  default     = "Standard_D4ads_v6"
}

variable "user_node_pool_eviction_policy" {
  description = "Eviction policy for Spot VMs: Delete or Deallocate"
  type        = string
  default     = "Delete"
  validation {
    condition     = contains(["Delete", "Deallocate"], var.user_node_pool_eviction_policy)
    error_message = "user_node_pool_eviction_policy must be either 'Delete' or 'Deallocate'"
  }
}

variable "user_node_pool_spot_max_price" {
  description = "Maximum price for Spot instances in USD per hour. Use -1 for on-demand price cap."
  type        = number
  default     = -1
}

variable "node_max_pods" {
  description = "Most pods per node. Azure CNI reserves one subnet address for each, plus one per node."
  type        = number
  default     = 50
}

# Spot node pool configuration
variable "spot_node_pool_vm_size" {
  description = "VM size for the optional Spot node pool"
  type        = string
  default     = "Standard_D4ads_v6"
}

variable "spot_node_pool_max_count" {
  description = "Maximum nodes in the Spot pool, which scales from 0. 0 means no pool. Needs Spot (low-priority) vCPU quota."
  type        = number
  default     = 0
}

# Private cluster configuration
variable "private_cluster_enabled" {
  description = "Enable private cluster mode (no public endpoint)"
  type        = bool
  default     = false
}

# OIDC / Workload Identity
variable "oidc_issuer_enabled" {
  description = "Enable OIDC issuer for AKS (workload identity)"
  type        = bool
  default     = true
}

variable "workload_identity_enabled" {
  description = "Enable Azure Workload Identity"
  type        = bool
  default     = true
}

# Tags
variable "tags" { # tflint-ignore: terraform_unused_declarations
  description = "Tags to apply to all Azure resources"
  type        = map(string)
  default = {
    platform   = "fawkes"
    managed_by = "terraform"
  }
}

# DNS configuration
variable "dns_zone_name" {
  description = "Name of the DNS zone to create (e.g., fawkes.yourdomain.com). Set to null to skip DNS zone creation."
  type        = string
  default     = null
}

variable "create_dns_records" {
  description = "Whether to create DNS records for ingress. Requires dns_zone_name to be set and ingress-nginx to be deployed."
  type        = bool
  default     = false
}

variable "ingress_public_ip_name" {
  description = "Name of the public IP created by ingress-nginx LoadBalancer service. This is auto-generated by AKS."
  type        = string
  default     = "kubernetes"
}

# Backup configuration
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
  description = "Email address for backup failure alerts. Required: an unread placeholder is no alert."
  type        = string

  validation {
    condition     = can(regex("^[^@ ]+@[^@ ]+$", var.backup_alert_email)) && !endswith(var.backup_alert_email, "@example.com")
    error_message = "backup_alert_email must be a real address that someone reads."
  }
}
