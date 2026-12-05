# Azure Kubernetes Cluster (AKS) Module

Manages an Azure Kubernetes Service (AKS) cluster, extending the base kubernetes-cluster module.

## Usage

```hcl
module "aks" {
  source              = "../../modules/azure/kubernetes-cluster"
  cluster_name        = "fawkes-aks"
  location            = "eastus2"
  resource_group_name = module.rg.name
  subnet_id           = module.network.subnet_id
  node_vm_size        = "Standard_B2ms"
  node_count          = 3
  tags                = {
    environment = "dev"
    platform    = "fawkes"
  }
}
```

## Requirements

| Name      | Version    |
| --------- | ---------- |
| terraform | >= 1.6.0   |
| azurerm   | 5.14.0     |

## Inputs

| Name                            | Description                                     | Type           | Default           | Required |
| ------------------------------- | ----------------------------------------------- | -------------- | ----------------- | -------- |
| cluster_name                    | Name of the AKS cluster                         | `string`       | n/a               | yes      |
| location                        | Azure region for the AKS cluster                | `string`       | n/a               | yes      |
| resource_group_name             | Name of the resource group                      | `string`       | n/a               | yes      |
| subnet_id                       | ID of the subnet for AKS nodes                  | `string`       | n/a               | yes      |
| dns_prefix                      | DNS prefix for the AKS cluster                  | `string`       | `null`            | no       |
| node_vm_size                    | VM size for the default node pool               | `string`       | `"Standard_B2ms"` | no       |
| node_count                      | Number of nodes in the default node pool        | `number`       | `3`               | no       |
| only_critical_addons_enabled    | Enable only critical addons in system node pool | `bool`         | `true`            | no       |
| max_surge                       | Maximum surge during node pool upgrades         | `string`       | `"33%"`           | no       |
| enable_managed_identity         | Enable SystemAssigned managed identity          | `bool`         | `true`            | no       |
| enable_rbac                     | Enable Kubernetes RBAC                          | `bool`         | `true`            | no       |
| network_plugin                  | Network plugin for AKS                          | `string`       | `"azure"`         | no       |
| service_cidr                    | Service CIDR for Kubernetes services            | `string`       | `"10.1.0.0/16"`   | no       |
| dns_service_ip                  | DNS service IP                                  | `string`       | `"10.1.0.10"`     | no       |
| load_balancer_sku               | SKU for the load balancer                       | `string`       | `"standard"`      | no       |
| outbound_type                   | Outbound routing type                           | `string`       | `"loadBalancer"`  | no       |
| api_server_authorized_ip_ranges | Authorized IP ranges for API server (no default - required; 0.0.0.0/0 rejected) | `list(string)` | n/a | yes |
| tags                            | Tags to apply to the AKS cluster                | `map(string)`  | `{}`              | no       |

## Outputs

| Name                  | Description                                |
| --------------------- | ------------------------------------------ |
| cluster_id            | The ID of the AKS cluster                  |
| cluster_name          | The name of the AKS cluster                |
| cluster_fqdn          | The FQDN of the AKS cluster                |
| kube_config           | Kubernetes configuration (sensitive)       |
| kube_admin_config     | Kubernetes admin configuration (sensitive) |
| node_resource_group   | The node resource group created by AKS     |
| identity_principal_id | The Principal ID of the Managed Identity   |
| identity_tenant_id    | The Tenant ID of the Managed Identity      |

## Validation Rules

- Cluster name must be between 1 and 63 characters
- Cluster name must start and end with alphanumeric
- Node VM size must be a valid Azure VM SKU
- Node count must be between 1 and 1000
- Max surge must be a number or percentage
- Network plugin must be 'azure' or 'kubenet'
- Service CIDR must be a valid CIDR block
- DNS service IP must be a valid IP address
- Load balancer SKU must be 'basic' or 'standard'
- Outbound type must be 'loadBalancer' or 'userDefinedRouting'
- All authorized IP ranges must be valid CIDR blocks

## Migrating from Old Module

If you're using the old `azure-aks-cluster` module:

```hcl
# Old
module "aks" {
  source = "../../modules/azure-aks-cluster"
  # ...
}

# New
module "aks" {
  source = "../../modules/azure/kubernetes-cluster"
  # ...
}
```

The interface is identical - only the source path changes.

<!-- prettier-ignore-start -->
<!-- BEGIN_TF_DOCS -->
## Requirements

| Name | Version |
| ---- | ------- |
| <a name="requirement_terraform"></a> [terraform](#requirement_terraform) | >= 1.6.0 |
| <a name="requirement_azurerm"></a> [azurerm](#requirement_azurerm) | 5.14.0 |
| <a name="requirement_http"></a> [http](#requirement_http) | 3.4.5 |
| <a name="requirement_time"></a> [time](#requirement_time) | 0.13.1 |

## Providers

| Name | Version |
| ---- | ------- |
| <a name="provider_azurerm"></a> [azurerm](#provider_azurerm) | 5.14.0 |
| <a name="provider_http"></a> [http](#provider_http) | 3.4.5 |
| <a name="provider_time"></a> [time](#provider_time) | 0.13.1 |

## Resources

| Name | Type |
| ---- | ---- |
| [azurerm_kubernetes_cluster.main](https://registry.terraform.io/providers/hashicorp/azurerm/5.14.0/docs/resources/kubernetes_cluster) | resource |
| [azurerm_kubernetes_cluster_node_pool.additional](https://registry.terraform.io/providers/hashicorp/azurerm/5.14.0/docs/resources/kubernetes_cluster_node_pool) | resource |
| [azurerm_kubernetes_cluster_node_pool.spot](https://registry.terraform.io/providers/hashicorp/azurerm/5.14.0/docs/resources/kubernetes_cluster_node_pool) | resource |
| [azurerm_kubernetes_cluster_node_pool.user_pool](https://registry.terraform.io/providers/hashicorp/azurerm/5.14.0/docs/resources/kubernetes_cluster_node_pool) | resource |
| [azurerm_log_analytics_workspace.main](https://registry.terraform.io/providers/hashicorp/azurerm/5.14.0/docs/resources/log_analytics_workspace) | resource |
| [azurerm_monitor_diagnostic_setting.aks](https://registry.terraform.io/providers/hashicorp/azurerm/5.14.0/docs/resources/monitor_diagnostic_setting) | resource |
| [azurerm_role_assignment.aks_cluster_admin](https://registry.terraform.io/providers/hashicorp/azurerm/5.14.0/docs/resources/role_assignment) | resource |
| [time_sleep.wait_for_rbac](https://registry.terraform.io/providers/hashicorp/time/0.13.1/docs/resources/sleep) | resource |

## Inputs

| Name | Description | Type | Default | Required |
| ---- | ----------- | ---- | ------- | :------: |
| <a name="input_api_server_authorized_ip_ranges"></a> [api_server_authorized_ip_ranges](#input_api_server_authorized_ip_ranges) | Authorized IP ranges for AKS API server access. NO DEFAULT - each caller must explicitly decide. Provide the CIDRs that may reach the API server; use [] ONLY for a fully private cluster (the api_server_access_profile block is omitted). 0.0.0.0/0 is rejected; public open access is not allowed | `list(string)` | n/a | yes |
| <a name="input_cluster_name"></a> [cluster_name](#input_cluster_name) | Name of the AKS cluster | `string` | n/a | yes |
| <a name="input_location"></a> [location](#input_location) | Azure region for the AKS cluster | `string` | n/a | yes |
| <a name="input_resource_group_name"></a> [resource_group_name](#input_resource_group_name) | Name of the resource group | `string` | n/a | yes |
| <a name="input_subnet_id"></a> [subnet_id](#input_subnet_id) | ID of the subnet for AKS nodes | `string` | n/a | yes |
| <a name="input_additional_node_pools"></a> [additional_node_pools](#input_additional_node_pools) | Additional user node pools (map of pool configs) | <pre>map(object({<br/>    vm_size             = string<br/>    node_count          = optional(number)<br/>    min_count           = optional(number)<br/>    max_count           = optional(number)<br/>    enable_auto_scaling = optional(bool, true)<br/>    os_disk_size_gb     = optional(number)<br/>    os_disk_type        = optional(string)<br/>    max_pods            = optional(number)<br/>    node_labels         = optional(map(string), {})<br/>    node_taints         = optional(list(string), [])<br/>    max_surge           = optional(string)<br/>    zones               = optional(list(string))<br/>    tags                = optional(map(string), {})<br/>  }))</pre> | `{}` | no |
| <a name="input_availability_zones"></a> [availability_zones](#input_availability_zones) | Availability zones for node pools (null = Azure auto-selects) | `list(string)` | `null` | no |
| <a name="input_azure_ad_admin_group_object_ids"></a> [azure_ad_admin_group_object_ids](#input_azure_ad_admin_group_object_ids) | List of Azure AD group object IDs for cluster admin access | `list(string)` | `[]` | no |
| <a name="input_azure_rbac_enabled"></a> [azure_rbac_enabled](#input_azure_rbac_enabled) | Enable Azure RBAC (when azure_active_directory_role_based_access_control is enabled) | `bool` | `true` | no |
| <a name="input_default_node_pool_name"></a> [default_node_pool_name](#input_default_node_pool_name) | Name of the default (system) node pool | `string` | `"system"` | no |
| <a name="input_diagnostic_log_categories"></a> [diagnostic_log_categories](#input_diagnostic_log_categories) | Log categories for diagnostic settings | `list(string)` | <pre>[<br/>  "kube-apiserver",<br/>  "kube-controller-manager",<br/>  "cluster-autoscaler",<br/>  "kube-scheduler",<br/>  "kube-audit",<br/>  "kube-audit-admin",<br/>  "guard"<br/>]</pre> | no |
| <a name="input_dns_prefix"></a> [dns_prefix](#input_dns_prefix) | DNS prefix for the AKS cluster (defaults to cluster_name-dns if not set) | `string` | `null` | no |
| <a name="input_dns_service_ip"></a> [dns_service_ip](#input_dns_service_ip) | DNS service IP (must be within service_cidr) | `string` | `"10.1.0.10"` | no |
| <a name="input_enable_auto_scaling"></a> [enable_auto_scaling](#input_enable_auto_scaling) | Enable auto-scaling for the default node pool | `bool` | `true` | no |
| <a name="input_enable_azure_monitor"></a> [enable_azure_monitor](#input_enable_azure_monitor) | Enable Azure Monitor Container Insights (OMS agent) | `bool` | `false` | no |
| <a name="input_enable_azure_policy"></a> [enable_azure_policy](#input_enable_azure_policy) | Enable Azure Policy add-on | `bool` | `false` | no |
| <a name="input_enable_azure_rbac"></a> [enable_azure_rbac](#input_enable_azure_rbac) | Enable Azure RBAC for Kubernetes authorization | `bool` | `true` | no |
| <a name="input_enable_diagnostic_settings"></a> [enable_diagnostic_settings](#input_enable_diagnostic_settings) | Enable diagnostic settings for the cluster | `bool` | `true` | no |
| <a name="input_enable_http_application_routing"></a> [enable_http_application_routing](#input_enable_http_application_routing) | Enable HTTP application routing addon (not recommended for production) | `bool` | `false` | no |
| <a name="input_enable_managed_identity"></a> [enable_managed_identity](#input_enable_managed_identity) | Enable SystemAssigned managed identity for the cluster | `bool` | `true` | no |
| <a name="input_enable_october_2025_security_features"></a> [enable_october_2025_security_features](#input_enable_october_2025_security_features) | Enable OIDC issuer and workload identity (oct 2025 security baseline) | `bool` | `true` | no |
| <a name="input_enable_rbac"></a> [enable_rbac](#input_enable_rbac) | Enable Kubernetes RBAC | `bool` | `true` | no |
| <a name="input_enable_spot_node_pool"></a> [enable_spot_node_pool](#input_enable_spot_node_pool) | Add a second, Spot-priced node pool alongside the (always regular-priced) system pool | `bool` | `false` | no |
| <a name="input_enable_user_node_pool"></a> [enable_user_node_pool](#input_enable_user_node_pool) | Add a regular-priced, untainted user node pool for normal workloads, alongside the system pool (which may have only_critical_addons_enabled set) and any Spot pool | `bool` | `false` | no |
| <a name="input_enable_vertical_pod_autoscaler"></a> [enable_vertical_pod_autoscaler](#input_enable_vertical_pod_autoscaler) | Enable Vertical Pod Autoscaler (recommendation mode only) | `bool` | `true` | no |
| <a name="input_environment"></a> [environment](#input_environment) | Environment name (dev, stage, prod) | `string` | `"dev"` | no |
| <a name="input_kubernetes_version"></a> [kubernetes_version](#input_kubernetes_version) | Kubernetes patch version for the AKS control plane and node pools | `string` | `"1.37.1"` | no |
| <a name="input_load_balancer_managed_outbound_ip_count"></a> [load_balancer_managed_outbound_ip_count](#input_load_balancer_managed_outbound_ip_count) | Number of managed outbound IPs for standard load balancer | `number` | `1` | no |
| <a name="input_load_balancer_sku"></a> [load_balancer_sku](#input_load_balancer_sku) | SKU for the load balancer | `string` | `"standard"` | no |
| <a name="input_log_analytics_workspace_id"></a> [log_analytics_workspace_id](#input_log_analytics_workspace_id) | Log Analytics workspace ID for Azure Monitor (optional; creates one if not provided and enable_azure_monitor=true) | `string` | `null` | no |
| <a name="input_log_retention_days"></a> [log_retention_days](#input_log_retention_days) | Log retention days for Log Analytics workspace | `number` | `30` | no |
| <a name="input_maintenance_window"></a> [maintenance_window](#input_maintenance_window) | Maintenance window configuration (optional) | `any` | `null` | no |
| <a name="input_max_surge"></a> [max_surge](#input_max_surge) | Maximum surge during node pool upgrades | `string` | `"33%"` | no |
| <a name="input_network_plugin"></a> [network_plugin](#input_network_plugin) | Network plugin for AKS (azure or kubenet) | `string` | `"azure"` | no |
| <a name="input_network_plugin_mode"></a> [network_plugin_mode](#input_network_plugin_mode) | Network plugin mode (Overlay or null for default) | `string` | `null` | no |
| <a name="input_network_policy"></a> [network_policy](#input_network_policy) | Network policy to use (azure or calico) | `string` | `"azure"` | no |
| <a name="input_node_count"></a> [node_count](#input_node_count) | Number of nodes in the default node pool | `number` | `3` | no |
| <a name="input_node_labels"></a> [node_labels](#input_node_labels) | Labels to apply to the default node pool | `map(string)` | `{}` | no |
| <a name="input_node_max_count"></a> [node_max_count](#input_node_max_count) | Maximum node count for auto-scaling (default node pool) | `number` | `3` | no |
| <a name="input_node_max_pods"></a> [node_max_pods](#input_node_max_pods) | Maximum pods per node | `number` | `50` | no |
| <a name="input_node_min_count"></a> [node_min_count](#input_node_min_count) | Minimum node count for auto-scaling (default node pool) | `number` | `1` | no |
| <a name="input_node_os_disk_size_gb"></a> [node_os_disk_size_gb](#input_node_os_disk_size_gb) | OS disk size in GB for node pools | `number` | `128` | no |
| <a name="input_node_os_disk_type"></a> [node_os_disk_type](#input_node_os_disk_type) | OS disk type for node pools | `string` | `"Ephemeral"` | no |
| <a name="input_node_vm_size"></a> [node_vm_size](#input_node_vm_size) | VM size for the default node pool | `string` | `"Standard_B2ms"` | no |
| <a name="input_oidc_issuer_enabled"></a> [oidc_issuer_enabled](#input_oidc_issuer_enabled) | Enable OIDC issuer for AKS (required for workload identity) | `bool` | `true` | no |
| <a name="input_only_critical_addons_enabled"></a> [only_critical_addons_enabled](#input_only_critical_addons_enabled) | Enable only critical addons in the system node pool | `bool` | `true` | no |
| <a name="input_outbound_type"></a> [outbound_type](#input_outbound_type) | Outbound routing type | `string` | `"loadBalancer"` | no |
| <a name="input_private_cluster_enabled"></a> [private_cluster_enabled](#input_private_cluster_enabled) | Enable private cluster mode (no public API server endpoint) | `bool` | `false` | no |
| <a name="input_service_cidr"></a> [service_cidr](#input_service_cidr) | Service CIDR for Kubernetes services | `string` | `"10.1.0.0/16"` | no |
| <a name="input_sku_tier"></a> [sku_tier](#input_sku_tier) | SKU tier for the AKS cluster (Free or Standard) | `string` | `"Free"` | no |
| <a name="input_spot_eviction_policy"></a> [spot_eviction_policy](#input_spot_eviction_policy) | What happens to a Spot node when Azure reclaims it | `string` | `"Delete"` | no |
| <a name="input_spot_max_price"></a> [spot_max_price](#input_spot_max_price) | Maximum hourly price (USD) per Spot node; -1 means pay up to the regular on-demand price (Azure's recommended default - avoids eviction purely on price, only capacity-driven eviction remains possible) | `number` | `-1` | no |
| <a name="input_spot_node_count"></a> [spot_node_count](#input_spot_node_count) | Number of nodes in the Spot node pool | `number` | `2` | no |
| <a name="input_spot_vm_size"></a> [spot_vm_size](#input_spot_vm_size) | VM size for the Spot node pool | `string` | `"Standard_D4s_v3"` | no |
| <a name="input_spot_zones"></a> [spot_zones](#input_spot_zones) | Availability zones for the Spot node pool (null = Azure auto-selects across all zones - fails outright if the chosen VM size is restricted in a zone for this subscription). Set explicitly to route around a known per-subscription zone restriction. | `list(string)` | `null` | no |
| <a name="input_system_zones"></a> [system_zones](#input_system_zones) | Availability zones for the system node pool (null = Azure auto-selects across all zones - fails outright if the chosen VM size is restricted in a zone for this subscription). Set explicitly to route around a known per-subscription zone restriction. | `list(string)` | `null` | no |
| <a name="input_tags"></a> [tags](#input_tags) | Tags to apply to the AKS cluster | `map(string)` | `{}` | no |
| <a name="input_user_node_count"></a> [user_node_count](#input_user_node_count) | Number of nodes in the user node pool | `number` | `2` | no |
| <a name="input_user_vm_size"></a> [user_vm_size](#input_user_vm_size) | VM size for the user node pool | `string` | `"Standard_B2ms"` | no |
| <a name="input_user_zones"></a> [user_zones](#input_user_zones) | Availability zones for the user node pool (null = Azure auto-selects) | `list(string)` | `null` | no |
| <a name="input_workload_identity_enabled"></a> [workload_identity_enabled](#input_workload_identity_enabled) | Enable Azure Workload Identity | `bool` | `true` | no |

## Outputs

| Name | Description |
| ---- | ----------- |
| <a name="output_cluster_fqdn"></a> [cluster_fqdn](#output_cluster_fqdn) | The FQDN of the AKS cluster |
| <a name="output_cluster_id"></a> [cluster_id](#output_cluster_id) | The ID of the AKS cluster |
| <a name="output_cluster_name"></a> [cluster_name](#output_cluster_name) | The name of the AKS cluster |
| <a name="output_identity_principal_id"></a> [identity_principal_id](#output_identity_principal_id) | The Principal ID of the System Assigned Managed Identity |
| <a name="output_identity_tenant_id"></a> [identity_tenant_id](#output_identity_tenant_id) | The Tenant ID of the System Assigned Managed Identity |
| <a name="output_kube_admin_config"></a> [kube_admin_config](#output_kube_admin_config) | Kubernetes admin configuration for the cluster |
| <a name="output_kube_config"></a> [kube_config](#output_kube_config) | Kubernetes configuration for the cluster |
| <a name="output_kube_config_raw"></a> [kube_config_raw](#output_kube_config_raw) | Raw kubeconfig for the AKS cluster |
| <a name="output_node_resource_group"></a> [node_resource_group](#output_node_resource_group) | The node resource group created by AKS |
| <a name="output_oidc_issuer_url"></a> [oidc_issuer_url](#output_oidc_issuer_url) | OIDC issuer URL for AKS (used for federated identity) |
<!-- END_TF_DOCS -->
<!-- prettier-ignore-end -->
