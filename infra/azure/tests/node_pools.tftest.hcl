# Node pool sizes, the opt-in Spot pool and the addresses they need.
# Run: terraform init -backend=false && terraform test

mock_provider "azurerm" {
  mock_data "azurerm_client_config" {
    defaults = {
      object_id       = "00000000-0000-0000-0000-000000000001"
      tenant_id       = "00000000-0000-0000-0000-000000000002"
      subscription_id = "00000000-0000-0000-0000-000000000003"
    }
  }
}
mock_provider "local" {}
mock_provider "http" {
  mock_data "http" {
    defaults = { response_body = "203.0.113.7" }
  }
}

variables {
  backup_alert_email = "alerts@fawkes.dev"
}

run "default_sizes_and_no_spot_pool" {
  command = plan

  assert {
    condition     = azurerm_kubernetes_cluster_node_pool.user.min_count == 3
    error_message = "the user pool keeps 3 nodes so the cluster can lose one (KubeCPUOvercommit)"
  }

  assert {
    condition     = azurerm_kubernetes_cluster.aks.default_node_pool[0].vm_size == "Standard_D4ads_v6"
    error_message = "B-series is not supported for system node pools"
  }
  assert {
    condition     = azurerm_kubernetes_cluster.aks.default_node_pool[0].temporary_name_for_rotation != null
    error_message = "without it, a new system VM size replaces the whole cluster"
  }
  assert {
    condition = (azurerm_kubernetes_cluster_node_pool.user.vm_size == "Standard_D4ads_v6" &&
    azurerm_kubernetes_cluster_node_pool.user.priority == "Regular")
    error_message = "the user pool runs stateful workloads, so it is Regular"
  }
  assert {
    condition     = length(azurerm_kubernetes_cluster_node_pool.spot) == 0
    error_message = "the Spot pool is opt-in: it needs Spot quota"
  }
  # Azure CNI reserves max_pods + 1 addresses per node, and Azure keeps 5.
  assert {
    condition = (pow(2, 32 - tonumber(split("/", var.aks_subnet_address_prefix)[1])) - 5 >=
    (var.system_node_pool_count + var.user_node_pool_max_count + 3 + 2) * (var.node_max_pods + 1))
    error_message = "the subnet cannot address every node at full scale, with surge nodes"
  }
}

run "spot_pool_scales_from_zero_and_repels_by_default" {
  command = plan

  variables {
    spot_node_pool_max_count = 3
  }

  assert {
    condition = (azurerm_kubernetes_cluster_node_pool.spot[0].priority == "Spot" &&
      azurerm_kubernetes_cluster_node_pool.spot[0].auto_scaling_enabled &&
      azurerm_kubernetes_cluster_node_pool.spot[0].min_count == 0 &&
    azurerm_kubernetes_cluster_node_pool.spot[0].max_count == 3)
    error_message = "Spot pool must autoscale from zero"
  }
  # AKS adds both itself; declaring them stops every later plan showing a change.
  assert {
    condition = contains(azurerm_kubernetes_cluster_node_pool.spot[0].node_taints,
    "kubernetes.azure.com/scalesetpriority=spot:NoSchedule")
    error_message = "only workloads that tolerate Spot may land there"
  }
  assert {
    condition     = azurerm_kubernetes_cluster_node_pool.spot[0].node_labels["kubernetes.azure.com/scalesetpriority"] == "spot"
    error_message = "workloads select Spot nodes by this label"
  }
}

# fawkes-dev.auto.tfvars loads by itself, so a plan with no -var-file targets the cluster that exists.
# Without it the defaults (eastus2, fawkes-rg, fawkes-aks) plan a replacement of the whole cluster.
run "plans_against_the_live_dev_cluster" {
  command = plan

  assert {
    condition = (
      azurerm_kubernetes_cluster.aks.name == "fawkes-dev-aks" &&
      azurerm_kubernetes_cluster.aks.location == "westeurope" &&
      azurerm_kubernetes_cluster.aks.resource_group_name == "fawkes-dev-rg" &&
      azurerm_kubernetes_cluster.aks.dns_prefix == "fawkes-dev"
    )
    error_message = "infra/azure/fawkes-dev.auto.tfvars must match fawkes-dev-aks, or a plan replaces the cluster"
  }
}
