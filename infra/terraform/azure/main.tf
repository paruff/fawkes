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
    http = {
      source  = "hashicorp/http"
      version = "3.4.5"
    }
    local = {
      source  = "hashicorp/local"
      version = "2.5.2"
    }
    time = {
      source  = "hashicorp/time"
      version = "0.13.1"
    }
  }

  backend "azurerm" {
    resource_group_name  = "fawkes-tfstate"
    storage_account_name = "fawkestfstate"
    container_name       = "tfstate"
    key                  = "azure.terraform.tfstate"
  }
}

provider "azurerm" {
  features {}
  subscription_id = var.subscription_id
  tenant_id       = var.tenant_id
}

locals {
  tags = {
    platform    = "fawkes"
    managed_by  = "terraform"
    environment = var.environment
  }
}

# Data source to get current public IP for API server access
data "http" "my_ip" {
  url = "https://ipv4.icanhazip.com"
}

# ============================================================================
# Resource Group
# ============================================================================
module "resource_group" {
  source = "../modules/azure/resource-group"

  name     = var.resource_group_name
  location = var.location
  tags     = local.tags
}

# ============================================================================
# Virtual Network and Subnet (simple network module matches infra/azure/)
# ============================================================================
module "network" {
  source = "../modules/azure/network"

  vnet_name           = "${var.cluster_name}-vnet"
  location            = var.location
  resource_group_name = module.resource_group.name
  address_space       = [var.vnet_address_space]

  subnet_name             = "${var.cluster_name}-aks-subnet"
  subnet_address_prefixes = [var.aks_subnet_address_prefix]

  tags = local.tags
}

# ============================================================================
# AKS Cluster (enhanced kubernetes-cluster module matches infra/azure/main.tf)
# ============================================================================
module "aks" {
  source = "../modules/azure/kubernetes-cluster"

  cluster_name        = var.cluster_name
  location            = var.location
  resource_group_name = module.resource_group.name
  subnet_id           = module.network.subnet_id
  kubernetes_version  = var.kubernetes_version

  # Node pool configuration matching infra/azure/main.tf
  default_node_pool_name = "system"
  node_vm_size           = var.system_node_pool_vm_size
  node_count             = var.system_node_pool_count
  node_min_count         = 1
  node_max_count         = 3
  enable_auto_scaling    = false
  node_os_disk_size_gb   = 128
  node_os_disk_type      = "Ephemeral"
  node_max_pods          = var.node_max_pods
  availability_zones     = null
  system_zones           = null

  # User node pool
  enable_user_node_pool = true
  user_vm_size          = var.user_node_pool_vm_size
  user_node_count       = 1
  user_zones            = null

  # Spot node pool
  enable_spot_node_pool = var.spot_node_pool_max_count > 0
  spot_vm_size          = var.spot_node_pool_vm_size
  spot_node_count       = var.spot_node_pool_max_count
  spot_zones            = null
  spot_eviction_policy  = var.user_node_pool_eviction_policy
  spot_max_price        = var.user_node_pool_spot_max_price

  # Network profile
  network_plugin                          = var.network_policy
  network_policy                          = var.network_policy
  service_cidr                            = var.service_cidr
  dns_service_ip                          = var.dns_service_ip
  load_balancer_sku                       = "standard"
  outbound_type                           = "loadBalancer"
  network_plugin_mode                     = null
  load_balancer_managed_outbound_ip_count = 1

  # Security features
  oidc_issuer_enabled             = var.oidc_issuer_enabled
  workload_identity_enabled       = var.workload_identity_enabled
  enable_vertical_pod_autoscaler  = true
  enable_azure_rbac               = true
  azure_rbac_enabled              = true
  azure_ad_admin_group_object_ids = []
  private_cluster_enabled         = var.private_cluster_enabled

  # API server access
  api_server_authorized_ip_ranges = ["${chomp(data.http.my_ip.response_body)}/32"]

  # Monitoring
  enable_azure_monitor            = false
  enable_azure_policy             = false
  enable_http_application_routing = false
  enable_diagnostic_settings      = true
  diagnostic_log_categories       = ["kube-apiserver", "kube-controller-manager", "cluster-autoscaler", "kube-scheduler", "kube-audit", "kube-audit-admin", "guard"]

  # Maintenance window (none by default)
  maintenance_window = null

  # Tags
  environment = var.environment
  tags        = local.tags
}

# ============================================================================
# Backup (matches infra/azure/backup.tf)
# ============================================================================
module "backup" {
  source = "../modules/azure/backup"

  cluster_name        = var.cluster_name
  location            = var.location
  resource_group_name = module.resource_group.name
  resource_group_id   = module.resource_group.id
  aks_subnet_id       = module.network.subnet_id

  backup_timezone           = var.backup_timezone
  backup_time               = var.backup_time
  backup_retention_daily    = var.backup_retention_daily
  backup_retention_weekly   = var.backup_retention_weekly
  backup_storage_redundancy = var.backup_storage_redundancy
  backup_alert_email        = var.backup_alert_email

  tags = local.tags
}

# ============================================================================
# DNS (matches infra/azure/dns.tf)
# ============================================================================
module "dns" {
  source = "../modules/azure/dns"

  dns_zone_name          = var.dns_zone_name
  create_dns_records     = var.create_dns_records
  ingress_public_ip_name = var.ingress_public_ip_name
  resource_group_name    = module.resource_group.name
  node_resource_group    = module.aks.node_resource_group
  aks_cluster_id         = module.aks.cluster_id
  tags                   = local.tags
}

# ============================================================================
# Kubeconfig (local file for scripts/ignite.sh)
# ============================================================================
resource "local_file" "kubeconfig" {
  content         = module.aks.kube_config_raw
  filename        = "${path.root}/.kube/config"
  file_permission = "0600"
}

# ============================================================================
# Outputs (matching infra/azure/outputs.tf)
# ============================================================================
output "resource_group_name" {
  description = "Name of the Azure Resource Group"
  value       = module.resource_group.name
}

output "cluster_name" {
  description = "Name of the AKS cluster"
  value       = module.aks.cluster_name
}

output "cluster_id" {
  description = "ID of the AKS cluster"
  value       = module.aks.cluster_id
}

output "kube_config" {
  description = "Kubeconfig for the AKS cluster"
  value       = module.aks.kube_config
  sensitive   = true
}

output "kubeconfig_path" {
  description = "Path where kubeconfig should be written"
  value       = "${path.root}/.kube/config"
}

output "host" {
  description = "Kubernetes API server endpoint"
  value       = module.aks.kube_config_raw != null ? jsondecode(module.aks.kube_config_raw).clusters[0].cluster.server : null
  sensitive   = true
}

output "cluster_fqdn" {
  description = "FQDN of the AKS cluster"
  value       = module.aks.cluster_fqdn
}

output "node_resource_group" {
  description = "Resource group containing AKS nodes"
  value       = module.aks.node_resource_group
}

output "oidc_issuer_url" {
  description = "OIDC issuer URL for AKS (used for federated identity)"
  value       = module.aks.oidc_issuer_url
}

output "vnet_id" {
  description = "ID of the virtual network"
  value       = module.network.vnet_id
}

output "aks_subnet_id" {
  description = "ID of the AKS subnet"
  value       = module.network.subnet_id
}

output "dns_zone_id" {
  description = "ID of the DNS zone (if created)"
  value       = module.dns.dns_zone_id
}

output "dns_zone_name" {
  description = "Name of the DNS zone (if created)"
  value       = module.dns.dns_zone_name
}

output "ingress_public_ip" {
  description = "Public IP address of the ingress controller (if DNS records are created)"
  value       = module.dns.ingress_public_ip
}

output "recovery_vault_name" {
  description = "Name of the Recovery Services vault for backups"
  value       = module.backup.recovery_vault_name
}

output "recovery_vault_id" {
  description = "ID of the Recovery Services vault"
  value       = module.backup.recovery_vault_id
}

output "disk_backup_vault_name" {
  description = "Name of the Data Protection backup vault for disk backups"
  value       = module.backup.disk_backup_vault_name
}

output "disk_backup_vault_id" {
  description = "ID of the Data Protection backup vault"
  value       = module.backup.disk_backup_vault_id
}

output "backup_policy_id" {
  description = "ID of the daily backup policy"
  value       = module.backup.backup_policy_id
}

output "disk_backup_policy_id" {
  description = "ID of the disk backup policy"
  value       = module.backup.disk_backup_policy_id
}
