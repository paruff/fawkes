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

# Phase A: a small copy of infra/azure's cluster on azurerm, with the same settings
# (OIDC, workload identity, Azure RBAC, VPA, Azure CNI and policy, manual node
# provisioning) but one node per pool. Apply it, then plan phase-b against this state.

terraform {
  required_version = ">= 1.11.0"

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "5.16.0"
    }
  }
}

provider "azurerm" {
  features {}
  subscription_id = var.subscription_id
}

module "resource_group" {
  source = "../../../modules/azure/resource-group"

  name     = "${var.name_prefix}-rg"
  location = var.location
  tags     = var.tags
}

module "network" {
  source = "../../../modules/azure/network"

  vnet_name               = "${var.name_prefix}-vnet"
  location                = module.resource_group.location
  resource_group_name     = module.resource_group.name
  address_space           = ["10.0.0.0/16"]
  subnet_name             = "${var.name_prefix}-aks-subnet"
  subnet_address_prefixes = ["10.0.4.0/22"]
  tags                    = var.tags
}

resource "azurerm_kubernetes_cluster" "aks" {
  name                = var.name_prefix
  location            = module.resource_group.location
  resource_group_name = module.resource_group.name
  dns_prefix          = var.name_prefix
  kubernetes_version  = var.kubernetes_version

  oidc_issuer_enabled       = true
  workload_identity_enabled = true

  default_node_pool {
    name                        = "system"
    orchestrator_version        = var.kubernetes_version
    vm_size                     = var.vm_size
    node_count                  = 1
    vnet_subnet_id              = module.network.subnet_id
    type                        = "VirtualMachineScaleSets"
    os_disk_size_gb             = 128
    max_pods                    = 50
    temporary_name_for_rotation = "sysrot"
    node_labels                 = { "nodepool-type" = "system", "environment" = "spike" }
    tags                        = merge(var.tags, { nodepool = "system" })
  }

  identity {
    type = "SystemAssigned"
  }

  network_profile {
    network_plugin    = "azure"
    network_policy    = "azure"
    dns_service_ip    = "10.1.0.10"
    service_cidr      = "10.1.0.0/16"
    load_balancer_sku = "standard"
  }

  workload_autoscaler_profile {
    vertical_pod_autoscaler_enabled = true
  }

  azure_active_directory_role_based_access_control {
    admin_group_object_ids = []
    azure_rbac_enabled     = true
  }

  private_cluster_enabled = false

  api_server_access_profile {
    authorized_ip_ranges = var.authorized_ip_ranges
  }

  node_provisioning_profile {
    mode = "Manual"
  }

  tags = var.tags
}

resource "azurerm_kubernetes_cluster_node_pool" "user" {
  name                        = "user"
  kubernetes_cluster_id       = azurerm_kubernetes_cluster.aks.id
  orchestrator_version        = var.kubernetes_version
  vm_size                     = var.vm_size
  vnet_subnet_id              = module.network.subnet_id
  auto_scaling_enabled        = true
  min_count                   = 1
  max_count                   = 1
  mode                        = "User"
  os_disk_size_gb             = 128
  max_pods                    = 50
  priority                    = "Regular"
  temporary_name_for_rotation = "userrot"
  node_labels                 = { "nodepool-type" = "user", "environment" = "spike" }
  tags                        = merge(var.tags, { nodepool = "user" })
}
