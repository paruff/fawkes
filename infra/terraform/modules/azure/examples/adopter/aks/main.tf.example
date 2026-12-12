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

# Adopter root 1 of 2: the network and the AKS cluster, built from a tagged Fawkes release
# (ADR-044, #2353). Copy this directory into your own infra repo. To upgrade, change the one
# version in the two `?ref=` strings below and read the `terraform plan` before it applies.
#
# v0.3.166 is the first release these roots can build from; it is not tagged yet (#2954). Until it
# is, the modules at v0.3.165 pin an older azurerm and lack inputs used here.
#
# State lives in your own Azure storage account. Pass it at init, never commit it:
#   terraform init -backend-config="resource_group_name=..." -backend-config="storage_account_name=..." \
#     -backend-config="container_name=..." -backend-config="key=aks.tfstate" -backend-config="use_azuread_auth=true"

terraform {
  required_version = ">= 1.6.0"

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "5.15.0" # ADR-040: the same exact version the release's modules pin; bump it with ?ref=
    }
  }

  backend "azurerm" {}
}

provider "azurerm" {
  features {}
  subscription_id = var.subscription_id
}

variable "subscription_id" {
  description = "Azure subscription that receives the cluster. Pass it with TF_VAR_subscription_id or a tfvars file kept out of git."
  type        = string
}

variable "location" {
  description = "Azure region for every resource, for example westeurope."
  type        = string
}

variable "name" {
  description = "Name prefix for the resource group, network and cluster, for example acme-platform."
  type        = string
}

variable "api_server_authorized_ips" {
  description = "CIDRs allowed to reach the AKS API server, for example your office or CI runner address as a /32. 0.0.0.0/0 is rejected by the module."
  type        = list(string)
}

variable "tags" {
  description = "Tags applied to every resource."
  type        = map(string)
  default     = {}
}

resource "azurerm_resource_group" "platform" {
  name     = "${var.name}-rg"
  location = var.location
  tags     = var.tags
}

module "vnet" {
  source = "git::https://github.com/paruff/fawkes.git//infra/terraform/modules/azure/vnet?ref=v0.3.166"

  vnet_name           = "${var.name}-vnet"
  location            = azurerm_resource_group.platform.location
  resource_group_name = azurerm_resource_group.platform.name
  address_space       = ["10.0.0.0/16"]

  public_subnets = [
    {
      name             = "public-subnet"
      address_prefixes = ["10.0.1.0/24"]
    }
  ]

  private_subnets = [
    {
      name             = "aks-subnet"
      address_prefixes = ["10.0.10.0/23"]
    }
  ]

  enable_nat_gateway = true
  tags               = var.tags
}

module "aks" {
  source = "git::https://github.com/paruff/fawkes.git//infra/terraform/modules/azure/aks?ref=v0.3.166"

  cluster_name        = "${var.name}-aks"
  location            = azurerm_resource_group.platform.location
  resource_group_name = azurerm_resource_group.platform.name
  subnet_id           = module.vnet.private_subnet_ids["aks-subnet"]

  api_server_authorized_ip_ranges = var.api_server_authorized_ips
  tags                            = var.tags
}

output "resource_group_name" {
  description = "Resource group that holds the cluster, for az aks get-credentials."
  value       = azurerm_resource_group.platform.name
}

output "cluster_name" {
  description = "AKS cluster name, for az aks get-credentials."
  value       = module.aks.cluster_name
}
