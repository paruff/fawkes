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

# An Azure DNS zone and, once ingress-nginx has its public IP, root and wildcard A
# records pointing at it. Called with count = 0 when no zone name is set.

terraform {
  required_version = ">= 1.6.0"

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = ">= 5.15.0, < 6.0.0" # the calling root pins the exact version
    }
  }
}

resource "azurerm_dns_zone" "fawkes" {
  name                = var.zone_name
  resource_group_name = var.resource_group_name
  tags                = var.tags
}

# The ingress controller's public IP. This read fails until ingress-nginx is deployed,
# so records stay off (create_records = false) until then.
data "azurerm_public_ip" "ingress" {
  count               = var.create_records ? 1 : 0
  name                = var.ingress_public_ip_name
  resource_group_name = var.node_resource_group
}

# A record for the root domain
resource "azurerm_dns_a_record" "root" {
  count               = var.create_records ? 1 : 0
  name                = "@"
  zone_name           = azurerm_dns_zone.fawkes.name
  resource_group_name = var.resource_group_name
  ttl                 = 300
  records             = [data.azurerm_public_ip.ingress[0].ip_address]
  tags                = var.tags
}

# Wildcard A record for all subdomains
resource "azurerm_dns_a_record" "wildcard" {
  count               = var.create_records ? 1 : 0
  name                = "*"
  zone_name           = azurerm_dns_zone.fawkes.name
  resource_group_name = var.resource_group_name
  ttl                 = 300
  records             = [data.azurerm_public_ip.ingress[0].ip_address]
  tags                = var.tags
}
