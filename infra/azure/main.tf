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

provider "azapi" {
  subscription_id = var.subscription_id
  tenant_id       = var.tenant_id
}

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

  # The AKS plan and apply run on the self-hosted runner on the LAN, so this is the LAN's address (#3486).
  backup_allowed_ips = [chomp(data.http.my_ip.response_body)]

  timezone           = var.backup_timezone
  daily_backup_time  = var.backup_time
  retention_daily    = var.backup_retention_daily
  retention_weekly   = var.backup_retention_weekly
  storage_redundancy = var.backup_storage_redundancy
  alert_email        = var.backup_alert_email
  tags               = var.tags

  # The AKS plan and apply run on the LAN's self-hosted runner, so this is the LAN's public address.
  key_vault_allowed_ips = [chomp(data.http.my_ip.response_body)]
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

# AKS cluster and its node pools, from the Azure Verified Module (KL-04 slice 3, #2689,
# docs/ai-sdlc/azure-aks-avm-module/plan.md). The module manages the cluster with the
# azapi provider. The moved blocks point at the module's old azurerm addresses, and
# the module's own moved blocks carry the state on to azapi: nothing is replaced.
# Proven on a throwaway copy first (infra/terraform/spikes/aks-avm, 2026-12-20).
locals {
  # The group AKS created for the nodes (its default name). The module replaces the cluster
  # if this differs from the live value, so it is set explicitly.
  node_resource_group = "MC_${var.resource_group_name}_${var.cluster_name}_${var.location}"

  # The original system pool. Dropped in step 4b of #3495, when sysv6 becomes the default pool.
  legacy_default_agent_pool = {
    name                 = "system"
    mode                 = "System"
    type                 = "VirtualMachineScaleSets"
    orchestrator_version = var.kubernetes_version
    vm_size              = var.system_node_pool_vm_size
    count_of             = var.system_node_pool_count
    vnet_subnet_id       = module.network.subnet_id
    os_disk_size_gb      = 128
    max_pods             = var.node_max_pods
    node_labels = {
      "nodepool-type" = "system"
      "environment"   = var.environment
    }
    tags = merge(var.tags, { nodepool = "system" })
  }

  # D4as_v6 system pool (#3495). An extra pool beside the old one, then the default pool once
  # legacy_system_pool_enabled is false.
  sysv6_pool = {
    name                 = "sysv6"
    mode                 = "System"
    type                 = "VirtualMachineScaleSets"
    orchestrator_version = var.kubernetes_version
    vm_size              = var.next_node_pool_vm_size
    count_of             = var.system_node_pool_count
    vnet_subnet_id       = module.network.subnet_id
    os_disk_size_gb      = 128
    max_pods             = var.node_max_pods
    node_labels = {
      "nodepool-type" = "system"
      "environment"   = var.environment
    }
    tags = merge(var.tags, { nodepool = "sysv6" })
  }

  default_agent_pool = var.legacy_system_pool_enabled ? local.legacy_default_agent_pool : local.sysv6_pool

  agent_pools = merge(
    { for name, pool in {
      user = {
        name                 = "user"
        mode                 = "User"
        type                 = "VirtualMachineScaleSets"
        orchestrator_version = var.kubernetes_version
        vm_size              = var.user_node_pool_vm_size
        vnet_subnet_id       = module.network.subnet_id
        enable_auto_scaling  = var.user_node_pool_enable_autoscaling
        # When autoscaling is enabled, specify min/max. Otherwise, set a fixed node count.
        min_count       = var.user_node_pool_enable_autoscaling ? var.user_node_pool_min_count : null
        max_count       = var.user_node_pool_enable_autoscaling ? var.user_node_pool_max_count : null
        count_of        = var.user_node_pool_enable_autoscaling ? null : var.user_node_pool_node_count
        os_disk_size_gb = 128
        max_pods        = var.node_max_pods
        # Spot instances for cost savings in dev (keep system pool Regular)
        scale_set_priority        = var.user_node_pool_priority
        scale_set_eviction_policy = var.user_node_pool_priority == "Spot" ? var.user_node_pool_eviction_policy : null
        spot_max_price            = var.user_node_pool_priority == "Spot" ? var.user_node_pool_spot_max_price : null
        node_labels = {
          "nodepool-type" = "user"
          "environment"   = var.environment
        }
        tags = merge(var.tags, { nodepool = "user" })
      }
    } : name => pool if var.legacy_user_pool_enabled },
    # Optional Spot pool beside the Regular user pool, for work that can be evicted.
    # Only pods that tolerate the Spot taint are scheduled here.
    var.spot_node_pool_max_count > 0 ? {
      spot = {
        name                      = "spot"
        mode                      = "User"
        type                      = "VirtualMachineScaleSets"
        orchestrator_version      = var.kubernetes_version
        vm_size                   = var.spot_node_pool_vm_size
        vnet_subnet_id            = module.network.subnet_id
        enable_auto_scaling       = true
        min_count                 = 0
        max_count                 = var.spot_node_pool_max_count
        os_disk_size_gb           = 128
        max_pods                  = var.node_max_pods
        scale_set_priority        = "Spot"
        scale_set_eviction_policy = "Delete"
        spot_max_price            = -1 # capped at the on-demand price
        # AKS adds this label and taint to every Spot pool; declared so plans stay clean.
        node_labels = {
          "nodepool-type"                         = "spot"
          "environment"                           = var.environment
          "kubernetes.azure.com/scalesetpriority" = "spot"
        }
        node_taints = ["kubernetes.azure.com/scalesetpriority=spot:NoSchedule"]
        tags        = merge(var.tags, { nodepool = "spot" })
      }
    } : {},
    # Pools that replace the ones above (#3495). Same labels, max_pods and (no) zones, so
    # workloads land on either set. A pool's VM size cannot change in place, so these come up
    # first and the old pools are removed in a separate change. Names are at most 12 characters.
    { for name, pool in {
      sysv6 = local.sysv6_pool
      userv6 = {
        name                 = "userv6"
        mode                 = "User"
        type                 = "VirtualMachineScaleSets"
        orchestrator_version = var.kubernetes_version
        vm_size              = var.next_node_pool_vm_size
        vnet_subnet_id       = module.network.subnet_id
        enable_auto_scaling  = var.user_node_pool_enable_autoscaling
        min_count            = var.user_node_pool_enable_autoscaling ? var.user_node_pool_min_count : null
        max_count            = var.user_node_pool_enable_autoscaling ? var.user_node_pool_max_count : null
        count_of             = var.user_node_pool_enable_autoscaling ? null : var.user_node_pool_node_count
        os_disk_size_gb      = 128
        max_pods             = var.node_max_pods
        node_labels = {
          "nodepool-type" = "user"
          "environment"   = var.environment
        }
        tags = merge(var.tags, { nodepool = "userv6" })
      }
    } : name => pool if var.next_node_pools_enabled && (name != "sysv6" || var.legacy_system_pool_enabled) }
  )
}

module "aks" {
  source  = "Azure/avm-res-containerservice-managedcluster/azurerm"
  version = "0.11.0"

  name                = var.cluster_name
  location            = module.resource_group.location
  parent_id           = module.resource_group.id
  dns_prefix          = var.dns_prefix
  kubernetes_version  = var.kubernetes_version
  node_resource_group = local.node_resource_group
  enable_telemetry    = false

  # Keep the API version azurerm used for this cluster. The module ignores the pool list in
  # its body, so a PUT resends the pools as Azure returned them, with preview-only fields
  # (upgradeStrategy, localDNSProfile). The module's default 2026-07-01 rejects those
  # ("unknown field upgradeStrategy", first live apply on 2026-12-21).
  resource_types = {
    containerservice_managed_clusters = "Microsoft.ContainerService/managedClusters@2026-09-02-preview"
  }

  managed_identities  = { system_assigned = true }
  oidc_issuer_profile = { enabled = var.oidc_issuer_enabled }
  security_profile    = { workload_identity = { enabled = var.workload_identity_enabled } }

  # Enable Azure RBAC
  enable_rbac = true
  aad_profile = {
    managed                = true
    enable_azure_rbac      = true
    admin_group_object_ids = []
  }

  network_profile = {
    network_plugin    = "azure"
    network_policy    = var.network_policy
    dns_service_ip    = var.dns_service_ip
    service_cidr      = var.service_cidr
    load_balancer_sku = "standard"
  }

  # Allow access from your current IPv4 address
  api_server_access_profile = {
    authorized_ip_ranges   = ["${chomp(data.http.my_ip.response_body)}/32"]
    enable_private_cluster = var.private_cluster_enabled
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
  workload_auto_scaler_profile = { vertical_pod_autoscaler = { enabled = true } }

  # Node pools are managed explicitly (no AKS Node Auto Provisioning)
  node_provisioning_profile = { mode = "Manual" }

  default_agent_pool = local.default_agent_pool
  agent_pools        = local.agent_pools

  tags = var.tags
}

moved {
  from = azurerm_kubernetes_cluster.aks
  to   = module.aks.azurerm_kubernetes_cluster.this
}

moved {
  from = azurerm_kubernetes_cluster_node_pool.user
  to   = module.aks.module.nodepools["user"].azurerm_kubernetes_cluster_node_pool.this[0]
}

moved {
  from = azurerm_kubernetes_cluster_node_pool.spot[0]
  to   = module.aks.module.nodepools["spot"].azurerm_kubernetes_cluster_node_pool.this[0]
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
  content         = module.aks.kube_config
  filename        = "${path.root}/.kube/config"
  file_permission = "0600"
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
  scope                = module.aks.resource_id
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
  node_resource_group    = module.aks.node_resource_group_name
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
