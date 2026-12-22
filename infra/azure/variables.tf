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

variable "dns_prefix" {
  description = "DNS prefix for AKS API Server"
  type        = string
  default     = "fawkes"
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

variable "user_node_pool_min_count" {
  description = "Minimum user pool nodes (auto-scaling). 3 keeps a node's worth of CPU spare (KubeCPUOvercommit)."
  type        = number
  default     = 3
}

variable "user_node_pool_max_count" {
  description = "Maximum node count for user node pool (auto-scaling)"
  type        = number
  default     = 3
}

variable "user_node_pool_enable_autoscaling" {
  description = "Enable autoscaling for the user node pool. When false, min/max must be null."
  type        = bool
  default     = true
}

variable "user_node_pool_node_count" {
  description = "Fixed node count when autoscaling is disabled"
  type        = number
  default     = 1
}

variable "user_node_pool_priority" {
  description = "VM priority for user node pool: Regular or Spot"
  type        = string
  default     = "Regular"
  validation {
    condition     = contains(["Regular", "Spot"], var.user_node_pool_priority)
    error_message = "user_node_pool_priority must be either 'Regular' or 'Spot'"
  }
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

# Replacing the node pools in place (#3495, docs/ai-sdlc/aks-d4as-v6/plan.md)
variable "next_node_pools_enabled" {
  description = "Add the next-generation pools (sysv6, userv6) beside the existing ones. AKS cannot resize a pool, so a size change adds new pools first and removes the old ones in a later change."
  type        = bool
  default     = false
}

variable "next_node_pool_vm_size" {
  description = "VM size for the next-generation pools. Standard_D4as_v6 has no local disk, which nothing in the platform uses."
  type        = string
  default     = "Standard_D4as_v6"
}

variable "legacy_user_pool_enabled" {
  description = "Keep the original user pool. Set false once the next-generation user pool (userv6) carries the workloads; AKS drains the old pool and respects PodDisruptionBudgets. The default system pool is not affected."
  type        = bool
  default     = true

  validation {
    condition     = var.legacy_user_pool_enabled || var.next_node_pools_enabled
    error_message = "legacy_user_pool_enabled can be false only when next_node_pools_enabled is true: the cluster needs a user pool."
  }
}

variable "legacy_system_pool_enabled" {
  description = "Keep the original system pool as the cluster's default pool. Set false once sysv6 should be the default pool instead; sysv6 then leaves agent_pools. Before applying, remove sysv6's two state entries (see docs/ai-sdlc/aks-d4as-v6/plan.md), or Terraform deletes the pool."
  type        = bool
  default     = true

  validation {
    condition     = var.legacy_system_pool_enabled || var.next_node_pools_enabled
    error_message = "legacy_system_pool_enabled can be false only when next_node_pools_enabled is true: the cluster needs a system pool."
  }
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
  default     = false # Changed from true - use public cluster for dev
}

# NOTE: Azure Container Registry variables removed - Fawkes uses Harbor
# NOTE: Azure Key Vault variables removed - Fawkes uses HashiCorp Vault

# Storage Account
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

variable "tags" {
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
  # Kept out of plan output: the repo is public and CI logs are readable by anyone.
  sensitive = true

  validation {
    condition     = can(regex("^[^@ ]+@[^@ ]+$", var.backup_alert_email)) && !endswith(var.backup_alert_email, "@example.com")
    error_message = "backup_alert_email must be a real address that someone reads."
  }
}
