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
  }
}

# Azure DNS Zone for custom domain (optional)
resource "azurerm_dns_zone" "fawkes" {
  count               = var.dns_zone_name != null ? 1 : 0
  name                = var.dns_zone_name
  resource_group_name = var.resource_group_name
  tags                = var.tags
}

# Data source to get the ingress controller's public IP
data "azurerm_public_ip" "ingress" {
  count               = var.dns_zone_name != null && var.create_dns_records ? 1 : 0
  name                = var.ingress_public_ip_name
  resource_group_name = var.node_resource_group

  depends_on = [var.aks_cluster_id]
}

# A record for root domain
resource "azurerm_dns_a_record" "root" {
  count               = var.dns_zone_name != null && var.create_dns_records ? 1 : 0
  name                = "@"
  zone_name           = azurerm_dns_zone.fawkes[0].name
  resource_group_name = var.resource_group_name
  ttl                 = 300
  records             = [data.azurerm_public_ip.ingress[0].ip_address]
  tags                = var.tags
}

# Wildcard A record for all subdomains (*.fawkes.yourdomain.com)
resource "azurerm_dns_a_record" "wildcard" {
  count               = var.dns_zone_name != null && var.create_dns_records ? 1 : 0
  name                = "*"
  zone_name           = azurerm_dns_zone.fawkes[0].name
  resource_group_name = var.resource_group_name
  ttl                 = 300
  records             = [data.azurerm_public_ip.ingress[0].ip_address]
  tags                = var.tags
}

# Output DNS nameservers for delegation
output "dns_zone_name_servers" {
  description = "Name servers for DNS zone delegation. Update your domain registrar with these nameservers."
  value       = var.dns_zone_name != null ? azurerm_dns_zone.fawkes[0].name_servers : []
}

output "dns_zone_id" {
  description = "ID of the DNS zone (if created)"
  value       = var.dns_zone_name != null ? azurerm_dns_zone.fawkes[0].id : null
}

output "dns_zone_name" {
  description = "Name of the DNS zone (if created)"
  value       = var.dns_zone_name
}

output "ingress_public_ip" {
  description = "Public IP address of the ingress controller (if DNS records are created)"
  value       = var.dns_zone_name != null && var.create_dns_records ? data.azurerm_public_ip.ingress[0].ip_address : null
}
