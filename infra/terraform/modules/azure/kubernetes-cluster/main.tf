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
    time = {
      source  = "hashicorp/time"
      version = "0.13.1"
    }
  }
}

# Data source to get current public IP for API server access
data "http" "my_ip" {
  count = var.enable_october_2025_security_features && length(var.api_server_authorized_ip_ranges) == 0 ? 1 : 0
  url   = "https://ipv4.icanhazip.com"
}

# AKS Cluster
resource "azurerm_kubernetes_cluster" "main" {
  name                = var.cluster_name
  location            = var.location
  resource_group_name = var.resource_group_name
  dns_prefix          = var.dns_prefix != null ? var.dns_prefix : "${var.cluster_name}-dns"
  kubernetes_version  = var.kubernetes_version
  sku_tier            = var.sku_tier

  default_node_pool {
    name                         = var.default_node_pool_name
    orchestrator_version         = var.kubernetes_version
    vm_size                      = var.node_vm_size
    node_count                   = var.enable_auto_scaling ? null : var.node_count
    vnet_subnet_id               = var.subnet_id
    type                         = "VirtualMachineScaleSets"
    only_critical_addons_enabled = var.only_critical_addons_enabled
    zones                        = var.system_zones != null ? var.system_zones : var.availability_zones

    os_disk_size_gb = var.node_os_disk_size_gb
    os_disk_type    = var.node_os_disk_type
    max_pods        = var.node_max_pods

    min_count = var.enable_auto_scaling ? var.node_min_count : null
    max_count = var.enable_auto_scaling ? var.node_max_count : null

    node_labels = merge(
      var.node_labels,
      {
        "nodepool-type" = "system"
        "environment"   = var.environment
      }
    )

    upgrade_settings {
      max_surge = var.max_surge
    }
  }

  node_provisioning_profile {
    mode = "Manual"
  }

  identity {
    type = var.enable_managed_identity ? "SystemAssigned" : "None"
  }

  oidc_issuer_enabled       = var.oidc_issuer_enabled
  workload_identity_enabled = var.workload_identity_enabled

  role_based_access_control_enabled = var.enable_rbac

  dynamic "azure_active_directory_role_based_access_control" {
    for_each = var.enable_azure_rbac ? [1] : []
    content {
      azure_rbac_enabled     = var.azure_rbac_enabled
      admin_group_object_ids = var.azure_ad_admin_group_object_ids
    }
  }

  network_profile {
    network_plugin      = var.network_plugin
    network_policy      = var.network_policy
    dns_service_ip      = var.dns_service_ip
    service_cidr        = var.service_cidr
    load_balancer_sku   = var.load_balancer_sku
    outbound_type       = var.outbound_type
    network_plugin_mode = var.network_plugin_mode

    dynamic "load_balancer_profile" {
      for_each = var.load_balancer_sku == "standard" ? [1] : []
      content {
        managed_outbound_ip_count = var.load_balancer_managed_outbound_ip_count
      }
    }
  }

  dynamic "api_server_access_profile" {
    for_each = length(var.api_server_authorized_ip_ranges) > 0 ? [1] : (var.enable_october_2025_security_features ? [1] : [])
    content {
      authorized_ip_ranges = length(var.api_server_authorized_ip_ranges) > 0 ? var.api_server_authorized_ip_ranges : ["${chomp(data.http.my_ip[0].response_body)}/32"]
    }
  }

  # Enable private cluster if requested
  private_cluster_enabled = var.private_cluster_enabled

  # Vertical Pod Autoscaler (recommendation mode)
  workload_autoscaler_profile {
    vertical_pod_autoscaler_enabled = var.enable_vertical_pod_autoscaler
  }

  # Azure Monitor Container Insights (OMS agent) - intentionally disabled by default
  # Fawkes runs its own native Prometheus/Grafana/Loki/Tempo observability stack
  # (ADR-038) - Container Insights was duplicating that ingestion into a
  # billed-per-GB Log Analytics workspace for no additional visibility.
  dynamic "oms_agent" {
    for_each = var.enable_azure_monitor ? [1] : []
    content {
      log_analytics_workspace_id = var.log_analytics_workspace_id
    }
  }

  # Azure Policy add-on
  azure_policy_enabled = var.enable_azure_policy

  # HTTP Application Routing (not recommended for production)
  http_application_routing_enabled = var.enable_http_application_routing

  # Maintenance Window
  dynamic "maintenance_window" {
    for_each = var.maintenance_window != null ? [var.maintenance_window] : []
    content {
      dynamic "allowed" {
        for_each = maintenance_window.value.allowed
        content {
          day   = allowed.value.day
          hours = allowed.value.hours
        }
      }
    }
  }

  tags = merge(
    var.tags,
    {
      Name = var.cluster_name
      Cost = "aks-control-plane"
    }
  )

  lifecycle {
    ignore_changes = [
      default_node_pool[0].node_count
    ]
  }
}

# Additional Node Pools
resource "azurerm_kubernetes_cluster_node_pool" "additional" {
  for_each = var.additional_node_pools

  name                  = each.key
  kubernetes_cluster_id = azurerm_kubernetes_cluster.main.id
  vm_size               = each.value.vm_size
  orchestrator_version  = var.kubernetes_version
  vnet_subnet_id        = var.subnet_id
  zones                 = lookup(each.value, "zones", var.availability_zones)

  node_count = lookup(each.value, "enable_auto_scaling", true) ? null : lookup(each.value, "node_count", 3)
  min_count  = lookup(each.value, "enable_auto_scaling", true) ? lookup(each.value, "min_count", 1) : null
  max_count  = lookup(each.value, "enable_auto_scaling", true) ? lookup(each.value, "max_count", 10) : null

  os_disk_size_gb = lookup(each.value, "os_disk_size_gb", var.node_os_disk_size_gb)
  os_disk_type    = lookup(each.value, "os_disk_type", var.node_os_disk_type)
  max_pods        = lookup(each.value, "max_pods", var.node_max_pods)

  node_labels = merge(
    lookup(each.value, "node_labels", {}),
    {
      "nodepool-type" = each.key
      "environment"   = var.environment
    }
  )
  node_taints = lookup(each.value, "node_taints", [])

  upgrade_settings {
    max_surge = lookup(each.value, "max_surge", var.max_surge)
  }

  tags = merge(
    var.tags,
    lookup(each.value, "tags", {}),
    {
      Name = "${var.cluster_name}-${each.key}"
      Cost = "aks-worker-nodes"
    }
  )

  lifecycle {
    ignore_changes = [
      node_count
    ]
  }
}

# User Node Pool (regular-priced, untainted)
resource "azurerm_kubernetes_cluster_node_pool" "user_pool" {
  count = var.enable_user_node_pool ? 1 : 0

  name                  = "usernp"
  kubernetes_cluster_id = azurerm_kubernetes_cluster.main.id
  orchestrator_version  = var.kubernetes_version
  vm_size               = var.user_vm_size
  node_count            = var.user_node_count
  vnet_subnet_id        = var.subnet_id
  mode                  = "User"
  zones                 = var.user_zones

  node_labels = merge(
    {
      "nodepool-type" = "user"
      "environment"   = var.environment
    }
  )

  tags = merge(
    var.tags,
    {
      Name = "${var.cluster_name}-user"
      Cost = "aks-worker-nodes"
    }
  )
}

# Spot Node Pool
resource "azurerm_kubernetes_cluster_node_pool" "spot" {
  count = var.enable_spot_node_pool ? 1 : 0

  name                  = "spotnp"
  kubernetes_cluster_id = azurerm_kubernetes_cluster.main.id
  orchestrator_version  = var.kubernetes_version
  vm_size               = var.spot_vm_size
  node_count            = var.spot_node_count
  vnet_subnet_id        = var.subnet_id
  mode                  = "User"
  zones                 = var.spot_zones

  priority        = "Spot"
  eviction_policy = var.spot_eviction_policy
  spot_max_price  = var.spot_max_price

  node_taints = ["kubernetes.azure.com/scalesetpriority=spot:NoSchedule"]
  node_labels = {
    "nodepool-type"                         = "spot"
    "environment"                           = var.environment
    "kubernetes.azure.com/scalesetpriority" = "spot"
  }

  tags = merge(
    var.tags,
    {
      Name = "${var.cluster_name}-spot"
      Cost = "aks-worker-nodes"
    }
  )
}

# Log Analytics Workspace (if not provided and Azure Monitor enabled)
resource "azurerm_log_analytics_workspace" "main" {
  count               = var.enable_azure_monitor && var.log_analytics_workspace_id == null ? 1 : 0
  name                = "${var.cluster_name}-logs"
  location            = var.location
  resource_group_name = var.resource_group_name
  sku                 = "PerGB2018"
  retention_in_days   = var.log_retention_days

  tags = merge(
    var.tags,
    {
      Name = "${var.cluster_name}-logs"
      Cost = "monitoring"
    }
  )
}

# Diagnostic Settings
resource "azurerm_monitor_diagnostic_setting" "aks" {
  count                      = var.enable_diagnostic_settings ? 1 : 0
  name                       = "${var.cluster_name}-diagnostics"
  target_resource_id         = azurerm_kubernetes_cluster.main.id
  log_analytics_workspace_id = var.log_analytics_workspace_id != null ? var.log_analytics_workspace_id : azurerm_log_analytics_workspace.main[0].id

  dynamic "enabled_log" {
    for_each = var.diagnostic_log_categories
    content {
      category = enabled_log.value
    }
  }
}

# Role assignment for current user (Cluster Admin)
data "azurerm_client_config" "current" {}

resource "azurerm_role_assignment" "aks_cluster_admin" {
  scope                = azurerm_kubernetes_cluster.main.id
  role_definition_name = "Azure Kubernetes Service RBAC Cluster Admin"
  principal_id         = data.azurerm_client_config.current.object_id
}

# Wait for role assignment propagation
resource "time_sleep" "wait_for_rbac" {
  depends_on = [azurerm_role_assignment.aks_cluster_admin]

  create_duration = "30s"
}
