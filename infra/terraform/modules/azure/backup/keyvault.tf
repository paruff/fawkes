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

# Backup for an AKS cluster: a Recovery Services vault with a daily VM policy, a
# Data Protection vault with a 4-hourly disk policy and its two role assignments,
# Off-cluster copies of each cluster's OpenBao unseal key (#3486 D6, owner's pick on question 7,
# 2026-12-23). One secret per cluster (openbao-unseal-key-aks, openbao-unseal-key-k3s-lan), written by
# hand once and readable only by whoever is given a data-plane role on this vault. No cluster reads it:
# the copy is restored by hand before OpenBao starts. Steps: docs/runbooks/epic-1-platform-operations.md.

variable "key_vault_allowed_ips" {
  description = "Public addresses that may reach the unseal-key vault (the LAN's). Bare addresses, no /32."
  type        = list(string)
}

data "azurerm_client_config" "current" {}

resource "azurerm_key_vault" "unseal_keys" {
  name                          = lower(substr(replace(replace("${var.name_prefix}unseal", "-", ""), "_", ""), 0, 24))
  resource_group_name           = var.resource_group_name
  location                      = var.location
  tenant_id                     = data.azurerm_client_config.current.tenant_id
  sku_name                      = "standard"
  rbac_authorization_enabled    = true
  purge_protection_enabled      = true
  soft_delete_retention_days    = 90
  public_network_access_enabled = true

  network_acls {
    default_action = "Deny"
    bypass         = "None"
    ip_rules       = var.key_vault_allowed_ips
  }

  tags = merge(var.tags, {
    component = "backup"
    purpose   = "openbao-unseal-key-copies"
  })
}
