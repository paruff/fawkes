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

# Azure AKS-specific variables extending base kubernetes-cluster module

variable "cluster_name" {
  description = "Name of the AKS cluster"
  type        = string

  validation {
    condition     = length(var.cluster_name) >= 1 && length(var.cluster_name) <= 63
    error_message = "Cluster name must be between 1 and 63 characters."
  }

  validation {
    condition     = can(regex("^[a-zA-Z0-9][a-zA-Z0-9-]*[a-zA-Z0-9]$", var.cluster_name))
    error_message = "Cluster name must start and end with alphanumeric, and contain only alphanumerics and hyphens."
  }
}

variable "location" {
  description = "Azure region for the AKS cluster"
  type        = string
}

variable "resource_group_name" {
  description = "Name of the resource group"
  type        = string
}

variable "dns_prefix" {
  description = "DNS prefix for the AKS cluster (defaults to cluster_name-dns if not set)"
  type        = string
  default     = null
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

variable "subnet_id" {
  description = "ID of the subnet for AKS nodes"
  type        = string
}

variable "node_vm_size" {
  description = "VM size for the default node pool"
  type        = string
  default     = "Standard_B2ms"

  validation {
    condition     = can(regex("^Standard_[A-Z][0-9]+[a-z]*s?(_v[0-9]+)?$", var.node_vm_size))
    error_message = "Node VM size must be a valid Azure VM SKU (e.g., Standard_B2ms, Standard_D2s_v3)."
  }
}

variable "node_count" {
  description = "Number of nodes in the default node pool"
  type        = number
  default     = 3

  validation {
    condition     = var.node_count >= 1 && var.node_count <= 1000
    error_message = "Node count must be between 1 and 1000."
  }
}

variable "only_critical_addons_enabled" {
  description = "Enable only critical addons in the system node pool"
  type        = bool
  default     = true
}

variable "enable_user_node_pool" {
  description = "Add a regular-priced, untainted user node pool for normal workloads, alongside the system pool (which may have only_critical_addons_enabled set) and any Spot pool"
  type        = bool
  default     = false
}

variable "user_vm_size" {
  description = "VM size for the user node pool"
  type        = string
  default     = "Standard_B2ms"
}

variable "user_node_count" {
  description = "Number of nodes in the user node pool"
  type        = number
  default     = 2
}

variable "user_zones" {
  description = "Availability zones for the user node pool (null = Azure auto-selects)"
  type        = list(string)
  default     = null
}

variable "system_zones" {
  description = "Availability zones for the system node pool (null = Azure auto-selects across all zones - fails outright if the chosen VM size is restricted in a zone for this subscription). Set explicitly to route around a known per-subscription zone restriction."
  type        = list(string)
  default     = null
}

variable "max_surge" {
  description = "Maximum surge during node pool upgrades"
  type        = string
  default     = "33%"

  validation {
    condition     = can(regex("^[0-9]+%?$", var.max_surge))
    error_message = "Max surge must be a number or percentage (e.g., '33%' or '10')."
  }
}

variable "enable_managed_identity" {
  description = "Enable SystemAssigned managed identity for the cluster"
  type        = bool
  default     = true
}

variable "enable_rbac" {
  description = "Enable Kubernetes RBAC"
  type        = bool
  default     = true
}

variable "network_plugin" {
  description = "Network plugin for AKS (azure or kubenet)"
  type        = string
  default     = "azure"

  validation {
    condition     = contains(["azure", "kubenet"], var.network_plugin)
    error_message = "Network plugin must be either 'azure' or 'kubenet'."
  }
}

variable "network_policy" {
  description = "Network policy to use (azure or calico)"
  type        = string
  default     = "azure"

  validation {
    condition     = contains(["azure", "calico"], var.network_policy)
    error_message = "Network policy must be either 'azure' or 'calico'."
  }
}

variable "service_cidr" {
  description = "Service CIDR for Kubernetes services"
  type        = string
  default     = "10.1.0.0/16"

  validation {
    condition     = can(cidrhost(var.service_cidr, 0))
    error_message = "Service CIDR must be a valid CIDR block (e.g., 10.1.0.0/16)."
  }
}

variable "dns_service_ip" {
  description = "DNS service IP (must be within service_cidr)"
  type        = string
  default     = "10.1.0.10"

  validation {
    condition     = can(regex("^([0-9]{1,3}\\.){3}[0-9]{1,3}$", var.dns_service_ip))
    error_message = "DNS service IP must be a valid IP address."
  }
}

variable "load_balancer_sku" {
  description = "SKU for the load balancer"
  type        = string
  default     = "standard"

  validation {
    condition     = contains(["basic", "standard"], var.load_balancer_sku)
    error_message = "Load balancer SKU must be either 'basic' or 'standard'."
  }
}

variable "outbound_type" {
  description = "Outbound routing type"
  type        = string
  default     = "loadBalancer"

  validation {
    condition     = contains(["loadBalancer", "userDefinedRouting"], var.outbound_type)
    error_message = "Outbound type must be either 'loadBalancer' or 'userDefinedRouting'."
  }
}

variable "api_server_authorized_ip_ranges" {
  description = "Authorized IP ranges for AKS API server access. Use [] for a fully private cluster (the api_server_access_profile block is omitted). If not set and enable_october_2025_security_features is true, the current public IP will be used. 0.0.0.0/0 is rejected; public open access is not allowed"
  type        = list(string)
  default     = []

  validation {
    condition = alltrue([
      for cidr in var.api_server_authorized_ip_ranges :
      can(cidrhost(cidr, 0))
    ])
    error_message = "All IP ranges must be valid CIDR blocks."
  }

  validation {
    condition     = alltrue([for cidr in var.api_server_authorized_ip_ranges : cidr != "0.0.0.0/0"])
    error_message = "0.0.0.0/0 is not allowed; specify explicit authorized IP ranges, or use [] only for a fully private cluster."
  }
}

variable "tags" {
  description = "Tags to apply to the AKS cluster"
  type        = map(string)
  default     = {}
}

# ============================================================================
# Optional Spot-priced user node pool
# AKS requires the default_node_pool (system pool, above) to run on regular
# VMs - system pods need guaranteed availability that Spot can't provide, so
# Spot capacity always goes in a separate user node pool. Off by default;
# enable to add larger, cheaper burst capacity for non-critical workloads
# (tag anything scheduled there as evictable - Spot nodes can be reclaimed
# by Azure at any time with a 30s notice).
# ============================================================================

variable "enable_spot_node_pool" {
  description = "Add a second, Spot-priced node pool alongside the (always regular-priced) system pool"
  type        = bool
  default     = false
}

variable "spot_vm_size" {
  description = "VM size for the Spot node pool"
  type        = string
  default     = "Standard_D4s_v3"

  validation {
    condition     = can(regex("^Standard_[A-Z][0-9]+[a-z]*s?(_v[0-9]+)?$", var.spot_vm_size))
    error_message = "Spot VM size must be a valid Azure VM SKU (e.g., Standard_D4s_v3)."
  }
}

variable "spot_node_count" {
  description = "Number of nodes in the Spot node pool"
  type        = number
  default     = 2

  validation {
    condition     = var.spot_node_count >= 1 && var.spot_node_count <= 1000
    error_message = "Spot node count must be between 1 and 1000."
  }
}

variable "spot_max_price" {
  description = "Maximum hourly price (USD) per Spot node; -1 means pay up to the regular on-demand price (Azure's recommended default - avoids eviction purely on price, only capacity-driven eviction remains possible)"
  type        = number
  default     = -1
}

variable "spot_zones" {
  description = "Availability zones for the Spot node pool (null = Azure auto-selects across all zones - fails outright if the chosen VM size is restricted in a zone for this subscription). Set explicitly to route around a known per-subscription zone restriction."
  type        = list(string)
  default     = null
}

variable "spot_eviction_policy" {
  description = "What happens to a Spot node when Azure reclaims it"
  type        = string
  default     = "Delete"

  validation {
    condition     = contains(["Delete", "Deallocate"], var.spot_eviction_policy)
    error_message = "Spot eviction policy must be either 'Delete' or 'Deallocate'."
  }
}

# ============================================================================
# Additional AKS features to match infra/azure/main.tf
# ============================================================================

variable "oidc_issuer_enabled" {
  description = "Enable OIDC issuer for AKS (required for workload identity)"
  type        = bool
  default     = true
}

variable "workload_identity_enabled" {
  description = "Enable Azure Workload Identity"
  type        = bool
  default     = true
}

variable "enable_vertical_pod_autoscaler" {
  description = "Enable Vertical Pod Autoscaler (recommendation mode only)"
  type        = bool
  default     = true
}

variable "enable_azure_rbac" {
  description = "Enable Azure RBAC for Kubernetes authorization"
  type        = bool
  default     = true
}

variable "azure_rbac_enabled" {
  description = "Enable Azure RBAC (when azure_active_directory_role_based_access_control is enabled)"
  type        = bool
  default     = true
}

variable "azure_ad_admin_group_object_ids" {
  description = "List of Azure AD group object IDs for cluster admin access"
  type        = list(string)
  default     = []
}

variable "private_cluster_enabled" {
  description = "Enable private cluster mode (no public API server endpoint)"
  type        = bool
  default     = false
}

variable "sku_tier" {
  description = "SKU tier for the AKS cluster (Free or Standard)"
  type        = string
  default     = "Free"

  validation {
    condition     = contains(["Free", "Standard"], var.sku_tier)
    error_message = "SKU tier must be either 'Free' or 'Standard'."
  }
}

variable "load_balancer_managed_outbound_ip_count" {
  description = "Number of managed outbound IPs for standard load balancer"
  type        = number
  default     = 1
}

variable "network_plugin_mode" {
  description = "Network plugin mode (Overlay or null for default)"
  type        = string
  default     = null

  validation {
    condition     = var.network_plugin_mode == null || contains(["Overlay"], var.network_plugin_mode)
    error_message = "Network plugin mode must be 'Overlay' or null."
  }
}

variable "enable_azure_monitor" {
  description = "Enable Azure Monitor Container Insights (OMS agent)"
  type        = bool
  default     = false
}

variable "log_analytics_workspace_id" {
  description = "Log Analytics workspace ID for Azure Monitor (optional; creates one if not provided and enable_azure_monitor=true)"
  type        = string
  default     = null
}

variable "log_retention_days" {
  description = "Log retention days for Log Analytics workspace"
  type        = number
  default     = 30
}

variable "enable_azure_policy" {
  description = "Enable Azure Policy add-on"
  type        = bool
  default     = false
}

variable "enable_http_application_routing" {
  description = "Enable HTTP application routing addon (not recommended for production)"
  type        = bool
  default     = false
}

variable "maintenance_window" {
  description = "Maintenance window configuration (optional)"
  type        = any
  default     = null
}

variable "enable_diagnostic_settings" {
  description = "Enable diagnostic settings for the cluster"
  type        = bool
  default     = true
}

variable "diagnostic_log_categories" {
  description = "Log categories for diagnostic settings"
  type        = list(string)
  default     = ["kube-apiserver", "kube-controller-manager", "cluster-autoscaler", "kube-scheduler", "kube-audit", "kube-audit-admin", "guard"]
}

variable "default_node_pool_name" {
  description = "Name of the default (system) node pool"
  type        = string
  default     = "system"
}

variable "node_os_disk_size_gb" {
  description = "OS disk size in GB for node pools"
  type        = number
  default     = 128
}

variable "node_os_disk_type" {
  description = "OS disk type for node pools"
  type        = string
  default     = "Ephemeral"

  validation {
    condition     = contains(["Ephemeral", "Managed"], var.node_os_disk_type)
    error_message = "OS disk type must be 'Ephemeral' or 'Managed'."
  }
}

variable "node_max_pods" {
  description = "Maximum pods per node"
  type        = number
  default     = 50
}

variable "node_min_count" {
  description = "Minimum node count for auto-scaling (default node pool)"
  type        = number
  default     = 1
}

variable "node_max_count" {
  description = "Maximum node count for auto-scaling (default node pool)"
  type        = number
  default     = 3
}

variable "enable_auto_scaling" {
  description = "Enable auto-scaling for the default node pool"
  type        = bool
  default     = true
}

variable "environment" {
  description = "Environment name (dev, stage, prod)"
  type        = string
  default     = "dev"
}

variable "availability_zones" {
  description = "Availability zones for node pools (null = Azure auto-selects)"
  type        = list(string)
  default     = null
}

variable "node_labels" {
  description = "Labels to apply to the default node pool"
  type        = map(string)
  default     = {}
}

variable "additional_node_pools" {
  description = "Additional user node pools (map of pool configs)"
  type = map(object({
    vm_size             = string
    node_count          = optional(number)
    min_count           = optional(number)
    max_count           = optional(number)
    enable_auto_scaling = optional(bool, true)
    os_disk_size_gb     = optional(number)
    os_disk_type        = optional(string)
    max_pods            = optional(number)
    node_labels         = optional(map(string), {})
    node_taints         = optional(list(string), [])
    max_surge           = optional(string)
    zones               = optional(list(string))
    tags                = optional(map(string), {})
  }))
  default = {}
}

variable "enable_october_2025_security_features" {
  description = "Enable OIDC issuer and workload identity (oct 2025 security baseline)"
  type        = bool
  default     = true
}
