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

# Phase B: the same cluster from Azure Verified Module avm-res-containerservice-managedcluster
# (azapi). moved blocks carry phase-a's azurerm state over; the module itself moves
# azurerm_kubernetes_cluster to azapi_resource the same way. The spike passes if the
# plan against phase-a's state shows only moves and no change to the cluster or pools.

terraform {
  required_version = ">= 1.11.0"

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "5.16.0"
    }
    azapi = {
      source  = "Azure/azapi"
      version = "2.14.0"
    }
    random = {
      source  = "hashicorp/random"
      version = "3.9.1"
    }
  }
}

provider "azurerm" {
  features {}
  subscription_id = var.subscription_id
}

provider "azapi" {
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

module "aks" {
  source  = "Azure/avm-res-containerservice-managedcluster/azurerm"
  version = "0.11.0"

  name               = var.name_prefix
  location           = module.resource_group.location
  parent_id          = module.resource_group.id
  dns_prefix         = var.name_prefix
  kubernetes_version = var.kubernetes_version
  enable_telemetry   = false

  managed_identities  = { system_assigned = true }
  oidc_issuer_profile = { enabled = true }
  security_profile    = { workload_identity = { enabled = true } }
  enable_rbac         = true
  aad_profile = {
    managed                = true
    enable_azure_rbac      = true
    admin_group_object_ids = []
  }

  network_profile = {
    network_plugin    = "azure"
    network_policy    = "azure"
    dns_service_ip    = "10.1.0.10"
    service_cidr      = "10.1.0.0/16"
    load_balancer_sku = "standard"
  }

  api_server_access_profile = {
    authorized_ip_ranges   = var.authorized_ip_ranges
    enable_private_cluster = false
  }

  workload_auto_scaler_profile = { vertical_pod_autoscaler = { enabled = true } }
  node_provisioning_profile    = { mode = "Manual" }

  default_agent_pool = {
    name                 = "system"
    mode                 = "System"
    type                 = "VirtualMachineScaleSets"
    orchestrator_version = var.kubernetes_version
    vm_size              = var.vm_size
    count_of             = 1
    vnet_subnet_id       = module.network.subnet_id
    os_disk_size_gb      = 128
    max_pods             = 50
    node_labels          = { "nodepool-type" = "system", "environment" = "spike" }
    tags                 = merge(var.tags, { nodepool = "system" })
  }

  agent_pools = {
    user = {
      name                 = "user"
      mode                 = "User"
      type                 = "VirtualMachineScaleSets"
      orchestrator_version = var.kubernetes_version
      vm_size              = var.vm_size
      enable_auto_scaling  = true
      min_count            = 1
      max_count            = 1
      count_of             = 1
      vnet_subnet_id       = module.network.subnet_id
      os_disk_size_gb      = 128
      max_pods             = 50
      scale_set_priority   = "Regular"
      node_labels          = { "nodepool-type" = "user", "environment" = "spike" }
      tags                 = merge(var.tags, { nodepool = "user" })
    }
  }

  tags = var.tags
}

# Our addresses move to the module's old azurerm addresses; the module's own moved
# blocks then carry them to azapi_resource (a second statement straight to azapi is
# refused as ambiguous).
moved {
  from = azurerm_kubernetes_cluster.aks
  to   = module.aks.azurerm_kubernetes_cluster.this
}

moved {
  from = azurerm_kubernetes_cluster_node_pool.user
  to   = module.aks.module.nodepools["user"].azurerm_kubernetes_cluster_node_pool.this[0]
}
