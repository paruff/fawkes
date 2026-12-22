# Node pool sizes, the opt-in Spot pool and the addresses they need.
# The pools are built for the AKS module (Azure/avm-res-containerservice-managedcluster)
# in local.default_agent_pool and local.agent_pools, so these checks read the locals.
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
mock_provider "azapi" {}
mock_provider "random" {}
mock_provider "http" {
  mock_data "http" {
    defaults = { response_body = "203.0.113.7" }
  }
}

variables {
  backup_alert_email = "alerts@fawkes.dev"
  # fawkes-dev.auto.tfvars drops the old user pool (#3495); most runs below check the pools as built
  # by default, so they ask for it. Runs that test the drop set it to false.
  legacy_user_pool_enabled = true
  # Likewise the old system pool, dropped in step 4b.
  legacy_system_pool_enabled = true
}

run "default_sizes_and_no_spot_pool" {
  command = plan

  assert {
    condition     = local.agent_pools.user.enable_auto_scaling && local.agent_pools.user.min_count == 3
    error_message = "the user pool keeps 3 nodes so the cluster can lose one (KubeCPUOvercommit)"
  }

  assert {
    condition     = local.default_agent_pool.vm_size == "Standard_D4ads_v6" && local.default_agent_pool.mode == "System"
    error_message = "B-series is not supported for system node pools"
  }
  assert {
    condition = (local.agent_pools.user.vm_size == "Standard_D4ads_v6" &&
    local.agent_pools.user.scale_set_priority == "Regular")
    error_message = "the user pool runs stateful workloads, so it is Regular"
  }
  assert {
    condition     = !contains(keys(local.agent_pools), "spot")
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
    condition = (local.agent_pools.spot.scale_set_priority == "Spot" &&
      local.agent_pools.spot.scale_set_eviction_policy == "Delete" &&
      local.agent_pools.spot.enable_auto_scaling &&
      local.agent_pools.spot.min_count == 0 &&
    local.agent_pools.spot.max_count == 3)
    error_message = "Spot pool must autoscale from zero"
  }
  # AKS adds both itself; declaring them stops every later plan showing a change.
  assert {
    condition = contains(local.agent_pools.spot.node_taints,
    "kubernetes.azure.com/scalesetpriority=spot:NoSchedule")
    error_message = "only workloads that tolerate Spot may land there"
  }
  assert {
    condition     = local.agent_pools.spot.node_labels["kubernetes.azure.com/scalesetpriority"] == "spot"
    error_message = "workloads select Spot nodes by this label"
  }
}

run "fixed_size_user_pool_when_autoscaling_is_off" {
  command = plan

  variables {
    user_node_pool_enable_autoscaling = false
    user_node_pool_node_count         = 4
  }

  assert {
    condition = (!local.agent_pools.user.enable_auto_scaling &&
      local.agent_pools.user.count_of == 4 &&
    local.agent_pools.user.min_count == null)
    error_message = "without autoscaling the user pool has a fixed node count and no min or max"
  }
}

# fawkes-dev.auto.tfvars loads by itself, so a plan with no -var-file targets the cluster that exists.
# Without it the defaults (eastus2, fawkes-rg, fawkes-aks) plan a replacement of the whole cluster.
run "plans_against_the_live_dev_cluster" {
  command = plan

  assert {
    condition = (
      module.aks.name == "fawkes-dev-aks" &&
      var.location == "westeurope" &&
      module.resource_group.name == "fawkes-dev-rg" &&
      var.dns_prefix == "fawkes-dev"
    )
    error_message = "infra/azure/fawkes-dev.auto.tfvars must match fawkes-dev-aks, or a plan replaces the cluster"
  }
  # The module replaces the cluster when properties.nodeResourceGroup in its body differs
  # from the live value (replace_triggers_refs), so it must name the group Azure created.
  assert {
    condition     = local.node_resource_group == "MC_fawkes-dev-rg_fawkes-dev-aks_westeurope"
    error_message = "the node resource group must match the live one, or the module replaces the cluster"
  }
}

# Replacing the pools in place (#3495): AKS cannot resize a pool, so D4as_v6 pools are added
# beside the old ones, then the old ones are removed in a later PR.
run "next_pools_are_off_by_default" {
  command = plan

  variables {
    next_node_pools_enabled = false
  }

  assert {
    condition     = !contains(keys(local.agent_pools), "userv6") && !contains(keys(local.agent_pools), "sysv6")
    error_message = "other clusters must not grow pools unless they opt in"
  }
}

run "next_pools_sit_beside_the_old_ones" {
  command = plan

  variables {
    next_node_pools_enabled = true
  }

  assert {
    condition = (local.agent_pools.userv6.vm_size == "Standard_D4as_v6" &&
    local.agent_pools.sysv6.vm_size == "Standard_D4as_v6")
    error_message = "the new pools use D4as_v6, which has no local disk"
  }
  assert {
    condition = (local.agent_pools.userv6.mode == "User" && local.agent_pools.sysv6.mode == "System" &&
    local.agent_pools.sysv6.count_of == var.system_node_pool_count)
    error_message = "one system pool and one user pool, as before"
  }
  assert {
    condition = (local.agent_pools.userv6.enable_auto_scaling &&
      local.agent_pools.userv6.min_count == var.user_node_pool_min_count &&
    local.agent_pools.userv6.max_count == var.user_node_pool_max_count)
    error_message = "the new user pool scales like the old one"
  }
  assert {
    condition = (local.agent_pools.userv6.node_labels["nodepool-type"] == "user" &&
      local.agent_pools.sysv6.node_labels["nodepool-type"] == "system" &&
      local.agent_pools.userv6.node_labels["environment"] == var.environment &&
    local.agent_pools.sysv6.node_labels["environment"] == var.environment)
    error_message = "workloads select nodes by the old pools' labels"
  }
  assert {
    condition = (local.agent_pools.userv6.max_pods == var.node_max_pods &&
    local.agent_pools.sysv6.max_pods == var.node_max_pods)
    error_message = "max_pods must match the old pools"
  }
  assert {
    condition     = !contains(keys(local.agent_pools.userv6), "zones") && !contains(keys(local.agent_pools.sysv6), "zones")
    error_message = "the old pools have no availability zones, so the new ones have none"
  }
  assert {
    condition     = local.agent_pools.user.vm_size == "Standard_D4ads_v6" && local.default_agent_pool.vm_size == "Standard_D4ads_v6"
    error_message = "the old pools stay untouched until the removal PR"
  }
  # Both sets of pools hold nodes during the overlap, plus surge nodes while upgrading.
  assert {
    condition = (pow(2, 32 - tonumber(split("/", var.aks_subnet_address_prefix)[1])) - 5 >=
    (var.system_node_pool_count * 2 + var.user_node_pool_max_count * 2 + 3 + 2) * (var.node_max_pods + 1))
    error_message = "the subnet cannot address both sets of nodes at full scale, with surge nodes"
  }
}

# Step 4a of #3495: once userv6 carries the workloads, the old user pool is dropped. The old
# system pool stays: it is the cluster's default pool and needs its own step.
run "legacy_user_pool_is_built_when_enabled" {
  command = plan

  assert {
    condition     = contains(keys(local.agent_pools), "user")
    error_message = "the user pool is built unless a cluster opts out"
  }
}

run "legacy_user_pool_can_be_dropped_leaving_userv6_and_the_default_pool" {
  command = plan

  variables {
    next_node_pools_enabled  = true
    legacy_user_pool_enabled = false
  }

  assert {
    condition     = !contains(keys(local.agent_pools), "user")
    error_message = "the old D4ads_v6 user pool is removed"
  }
  assert {
    condition = (contains(keys(local.agent_pools), "userv6") && contains(keys(local.agent_pools), "sysv6") &&
    local.default_agent_pool.name == "system")
    error_message = "the new pools and the default system pool stay"
  }
}

run "dropping_the_legacy_user_pool_without_its_replacement_is_refused" {
  command = plan

  variables {
    next_node_pools_enabled  = false
    legacy_user_pool_enabled = false
  }

  expect_failures = [var.legacy_user_pool_enabled]
}

# Step 4b of #3495: sysv6 becomes the cluster's default (system) pool and the old D4ads_v6 system
# pool leaves the config. sysv6 must not stay in agent_pools as well, or Terraform plans two pools
# with one name.
run "default_pool_is_the_old_system_pool_when_enabled" {
  command = plan

  assert {
    condition     = local.default_agent_pool.name == "system" && local.default_agent_pool.vm_size == "Standard_D4ads_v6"
    error_message = "the old system pool is the default until it is dropped"
  }
}

run "sysv6_becomes_the_default_pool" {
  command = plan

  variables {
    next_node_pools_enabled    = true
    legacy_system_pool_enabled = false
  }

  assert {
    condition = (local.default_agent_pool.name == "sysv6" &&
      local.default_agent_pool.vm_size == "Standard_D4as_v6" &&
    local.default_agent_pool.mode == "System")
    error_message = "sysv6 is the default System pool"
  }
  assert {
    condition     = !contains(keys(local.agent_pools), "sysv6") && contains(keys(local.agent_pools), "userv6")
    error_message = "sysv6 must not also be an extra pool; userv6 stays"
  }
  assert {
    condition = (local.default_agent_pool.count_of == var.system_node_pool_count &&
      local.default_agent_pool.max_pods == var.node_max_pods &&
    local.default_agent_pool.node_labels["nodepool-type"] == "system")
    error_message = "same node count, max_pods and label as the old system pool"
  }
}

run "dropping_the_legacy_system_pool_without_its_replacement_is_refused" {
  command = plan

  variables {
    next_node_pools_enabled    = false
    legacy_system_pool_enabled = false
  }

  expect_failures = [var.legacy_system_pool_enabled]
}
