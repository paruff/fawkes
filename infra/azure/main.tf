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

provider "azurerm" {
  # Features block is empty as no Azure-specific features are configured
  # Note: Key Vault configuration removed as Fawkes uses HashiCorp Vault
  features {}
  subscription_id = var.subscription_id
  tenant_id       = var.tenant_id
}

# Resource group, VNet and AKS subnet come from the shared modules (KL-04 slice 2,
# docs/ai-sdlc/azure-rg-network-module/plan.md). The moved blocks keep the live
# resources: state moves with the next apply and nothing is replaced.
module "resource_group" {
  source = "../terraform/modules/azure/resource-group"

  name     = var.resource_group_name
  location = var.location
  tags     = var.tags
}

module "network" {
  source = "../terraform/modules/azure/network"

  vnet_name               = "${var.cluster_name}-vnet"
  location                = module.resource_group.location
  resource_group_name     = module.resource_group.name
  address_space           = [var.vnet_address_space]
  subnet_name             = "${var.cluster_name}-aks-subnet"
  subnet_address_prefixes = [var.aks_subnet_address_prefix]
  # Required by the backup module's staging account network_rules
  # (backup.tf), which ACLs itself to this subnet - confirmed live via a real
  # apply failure ("SubnetsHaveNoServiceEndpointsConfigured") before it was added.
  subnet_service_endpoints = ["Microsoft.Storage"]
  tags                     = var.tags
}

moved {
  from = azurerm_resource_group.aks_rg
  to   = module.resource_group.azurerm_resource_group.main
}

moved {
  from = azurerm_virtual_network.aks_vnet
  to   = module.network.azurerm_virtual_network.main
}

moved {
  from = azurerm_subnet.aks_subnet
  to   = module.network.azurerm_subnet.main
}

# Backup for the cluster's persistent volumes, from the shared backup module (KL-04
# slice 4, docs/ai-sdlc/azure-backup-module/plan.md). The moved blocks keep the live
# vaults and their recovery points: nothing is replaced.
module "backup" {
  source = "../terraform/modules/azure/backup"

  name_prefix         = var.cluster_name
  location            = module.resource_group.location
  resource_group_name = module.resource_group.name
  resource_group_id   = module.resource_group.id
  staging_subnet_id   = module.network.subnet_id

  timezone           = var.backup_timezone
  daily_backup_time  = var.backup_time
  retention_daily    = var.backup_retention_daily
  retention_weekly   = var.backup_retention_weekly
  storage_redundancy = var.backup_storage_redundancy
  alert_email        = var.backup_alert_email
  tags               = var.tags
}

moved {
  from = azurerm_recovery_services_vault.aks_backup
  to   = module.backup.azurerm_recovery_services_vault.aks_backup
}

moved {
  from = azurerm_backup_policy_vm.daily_backup
  to   = module.backup.azurerm_backup_policy_vm.daily_backup
}

moved {
  from = azurerm_data_protection_backup_policy_disk.disk_backup_policy
  to   = module.backup.azurerm_data_protection_backup_policy_disk.disk_backup_policy
}

moved {
  from = azurerm_data_protection_backup_vault.disk_backup_vault
  to   = module.backup.azurerm_data_protection_backup_vault.disk_backup_vault
}

moved {
  from = azurerm_role_assignment.backup_vault_disk_reader
  to   = module.backup.azurerm_role_assignment.backup_vault_disk_reader
}

moved {
  from = azurerm_role_assignment.backup_vault_disk_snapshot
  to   = module.backup.azurerm_role_assignment.backup_vault_disk_snapshot
}

moved {
  from = azurerm_monitor_action_group.backup_alerts
  to   = module.backup.azurerm_monitor_action_group.backup_alerts
}

moved {
  from = azurerm_monitor_metric_alert.backup_failure
  to   = module.backup.azurerm_monitor_metric_alert.backup_failure
}

moved {
  from = azurerm_storage_account.backup_staging
  to   = module.backup.azurerm_storage_account.backup_staging
}

moved {
  from = azurerm_storage_container.backup_staging
  to   = module.backup.azurerm_storage_container.backup_staging
}

# AKS cluster with system and user node pools
resource "azurerm_kubernetes_cluster" "aks" {
  name                = var.cluster_name
  location            = module.resource_group.location
  resource_group_name = module.resource_group.name
  dns_prefix          = var.dns_prefix
  kubernetes_version  = var.kubernetes_version

  oidc_issuer_enabled       = var.oidc_issuer_enabled
  workload_identity_enabled = var.workload_identity_enabled

  # System node pool
  default_node_pool {
    name                 = "system"
    orchestrator_version = var.kubernetes_version
    vm_size              = var.system_node_pool_vm_size
    node_count           = var.system_node_pool_count
    vnet_subnet_id       = module.network.subnet_id
    type                 = "VirtualMachineScaleSets"
    os_disk_size_gb      = 128
    max_pods             = var.node_max_pods

    # Lets a new vm_size or max_pods replace this pool instead of the cluster.
    temporary_name_for_rotation = "sysrot"

    node_labels = {
      "nodepool-type" = "system"
      "environment"   = var.environment
    }

    tags = merge(var.tags, {
      nodepool = "system"
    })
  }

  identity {
    type = "SystemAssigned"
  }

  network_profile {
    network_plugin    = "azure"
    network_policy    = var.network_policy
    dns_service_ip    = var.dns_service_ip
    service_cidr      = var.service_cidr
    load_balancer_sku = "standard"
  }

  # Azure Monitor Container Insights (oms_agent) intentionally NOT enabled:
  # Fawkes runs its own native Prometheus/Grafana/Loki/Tempo observability
  # stack (ADR-038) - Container Insights was duplicating that ingestion
  # into a billed-per-GB Log Analytics workspace for no additional
  # visibility. Removed 2026-09-17 per an Azure Advisor cost review.

  # Vertical Pod Autoscaler addon (recommendation mode): installs the VPA
  # CRDs/controller cluster-wide. This alone doesn't rightsize anything -
  # it enables per-workload VerticalPodAutoscaler objects to be created
  # with updatePolicy.updateMode: "Off" (recommend only, never
  # auto-mutate pods) - see docs/KNOWN_LIMITATIONS.md for which workloads
  # still need one created.
  workload_autoscaler_profile {
    vertical_pod_autoscaler_enabled = true
  }

  # Enable Azure RBAC
  azure_active_directory_role_based_access_control {
    admin_group_object_ids = []
    azure_rbac_enabled     = true
  }

  # Private cluster configuration
  private_cluster_enabled = var.private_cluster_enabled

  # Allow access from your current IPv4 address
  api_server_access_profile {
    authorized_ip_ranges = [
      "${chomp(data.http.my_ip.response_body)}/32"
    ]
  }

  # Node pools are managed manually via azurerm_kubernetes_cluster_node_pool (no AKS Node Auto Provisioning)
  node_provisioning_profile {
    mode = "Manual"
  }

  tags = var.tags
}

# Writes the kubeconfig to the path outputs.tf's kubeconfig_path output
# declares. Without this, that output is just a string with nothing behind
# it - scripts/ignite.sh's try_set_kubeconfig_from_tf_outputs() checks for
# a file at this path, finds none, warns, and silently leaves KUBECONFIG
# pointed at whatever context was active before terraform ran (#1972 - can
# misdirect a deploy at the wrong cluster with no error). Azure RBAC is
# enabled on this cluster, so this raw kubeconfig uses client-cert auth
# only until scripts/lib/providers/azure.sh's own `kubelogin
# convert-kubeconfig` step runs against it (that step already exists
# downstream - this resource only needed to exist for it to have something
# to convert).
resource "local_file" "kubeconfig" {
  content         = azurerm_kubernetes_cluster.aks.kube_config_raw
  filename        = "${path.root}/.kube/config"
  file_permission = "0600"
}

# User node pool with auto-scaling
resource "azurerm_kubernetes_cluster_node_pool" "user" {
  name                  = "user"
  kubernetes_cluster_id = azurerm_kubernetes_cluster.aks.id
  orchestrator_version  = var.kubernetes_version
  vm_size               = var.user_node_pool_vm_size
  vnet_subnet_id        = module.network.subnet_id

  auto_scaling_enabled = var.user_node_pool_enable_autoscaling
  # When autoscaling is enabled, specify min/max. Otherwise, set a fixed node_count.
  min_count  = var.user_node_pool_enable_autoscaling ? var.user_node_pool_min_count : null
  max_count  = var.user_node_pool_enable_autoscaling ? var.user_node_pool_max_count : null
  node_count = var.user_node_pool_enable_autoscaling ? null : var.user_node_pool_node_count

  mode            = "User"
  os_disk_size_gb = 128
  max_pods        = var.node_max_pods

  # Spot instances for cost savings in dev (keep system pool Regular)
  priority        = var.user_node_pool_priority
  eviction_policy = var.user_node_pool_priority == "Spot" ? var.user_node_pool_eviction_policy : null
  spot_max_price  = var.user_node_pool_priority == "Spot" ? var.user_node_pool_spot_max_price : null

  # Required when updating properties like vm_size on existing pools
  temporary_name_for_rotation = "userrot"

  node_labels = {
    "nodepool-type" = "user"
    "environment"   = var.environment
  }

  tags = merge(var.tags, {
    nodepool = "user"
  })
}

# Optional Spot pool beside the Regular user pool, for work that can be evicted.
# Only pods that tolerate the Spot taint are scheduled here.
resource "azurerm_kubernetes_cluster_node_pool" "spot" {
  count = var.spot_node_pool_max_count > 0 ? 1 : 0

  name                  = "spot"
  kubernetes_cluster_id = azurerm_kubernetes_cluster.aks.id
  orchestrator_version  = var.kubernetes_version
  vm_size               = var.spot_node_pool_vm_size
  vnet_subnet_id        = module.network.subnet_id

  auto_scaling_enabled = true
  min_count            = 0
  max_count            = var.spot_node_pool_max_count

  mode            = "User"
  os_disk_size_gb = 128
  max_pods        = var.node_max_pods

  priority        = "Spot"
  eviction_policy = "Delete"
  spot_max_price  = -1 # capped at the on-demand price

  temporary_name_for_rotation = "spotrot"

  # AKS adds this label and taint to every Spot pool; declared so plans stay clean.
  node_labels = {
    "nodepool-type"                         = "spot"
    "environment"                           = var.environment
    "kubernetes.azure.com/scalesetpriority" = "spot"
  }
  node_taints = ["kubernetes.azure.com/scalesetpriority=spot:NoSchedule"]

  tags = merge(var.tags, {
    nodepool = "spot"
  })
}

# NOTE: Automated shutdown for cost optimization
# Azure AKS Start/Stop feature allows stopping and starting the cluster to save costs during off-hours.
# To manually stop the cluster:
#   az aks stop --name ${var.cluster_name} --resource-group ${var.resource_group_name}
# To manually start the cluster:
#   az aks start --name ${var.cluster_name} --resource-group ${var.resource_group_name}
#
# For automated shutdown schedules, consider using Azure Automation Runbooks or GitHub Actions
# to run the above commands on a schedule (e.g., stop at 8:00 PM EST, start at 8:00 AM EST)

# NOTE: Azure Container Registry (ACR) is NOT provisioned here.
# Fawkes uses a self-hosted Harbor instance for container registry.

# NOTE: Azure Key Vault is NOT provisioned here.
# Fawkes uses a self-hosted HashiCorp Vault instance for secret management.

# Get your current public IP (IPv4 only for AKS)
data "http" "my_ip" {
  url = "https://ipv4.icanhazip.com" # Forces IPv4 response
}

# Get current Azure client configuration
data "azurerm_client_config" "current" {}

# Grant cluster admin role to the current user
resource "azurerm_role_assignment" "aks_cluster_admin" {
  scope                = azurerm_kubernetes_cluster.aks.id
  role_definition_name = "Azure Kubernetes Service RBAC Cluster Admin"
  principal_id         = data.azurerm_client_config.current.object_id
}

# Wait for role assignment propagation
resource "time_sleep" "wait_for_rbac" {
  depends_on = [azurerm_role_assignment.aks_cluster_admin]

  create_duration = "30s"
}

# DNS zone and ingress records, from the shared dns module (KL-04 slice 5,
# docs/ai-sdlc/azure-dns-module/plan.md). Off unless dns_zone_name is set; the moved
# blocks keep an existing zone and records for installs that have them.
module "dns" {
  source = "../terraform/modules/azure/dns"
  count  = var.dns_zone_name != null ? 1 : 0

  zone_name              = var.dns_zone_name
  resource_group_name    = module.resource_group.name
  create_records         = var.create_dns_records
  ingress_public_ip_name = var.ingress_public_ip_name
  node_resource_group    = azurerm_kubernetes_cluster.aks.node_resource_group
  tags                   = var.tags
}

moved {
  from = azurerm_dns_zone.fawkes[0]
  to   = module.dns[0].azurerm_dns_zone.fawkes
}

moved {
  from = azurerm_dns_a_record.root[0]
  to   = module.dns[0].azurerm_dns_a_record.root[0]
}

moved {
  from = azurerm_dns_a_record.wildcard[0]
  to   = module.dns[0].azurerm_dns_a_record.wildcard[0]
}
