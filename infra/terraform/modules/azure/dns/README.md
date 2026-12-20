# Azure DNS module

An Azure DNS zone and, once ingress-nginx has its public IP, root (`@`) and wildcard (`*`)
A records pointing at it. Used by `infra/azure` (KL-04 slice 5), which calls it only when
`dns_zone_name` is set.

```hcl
module "dns" {
  source = "../terraform/modules/azure/dns"
  count  = var.dns_zone_name != null ? 1 : 0

  zone_name           = var.dns_zone_name
  resource_group_name = module.resource_group.name
  create_records      = var.create_dns_records
  node_resource_group = azurerm_kubernetes_cluster.aks.node_resource_group
}
```

Inputs and outputs are described in `variables.tf` and `outputs.tf`.
