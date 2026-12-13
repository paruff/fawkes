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

# Remote state for the AKS Argo CD release. infra/terraform/argocd stays backend-free so
# local ignite runs work; this root is the one CI plans and applies. The key matches what
# terraform-apply.yml writes (<TF_STATE_KEY_PREFIX>/<root path with - for />.tfstate), so a
# local `terraform import` and CI use the same state.
terraform {
  required_version = ">= 1.6.0"

  backend "azurerm" {
    resource_group_name  = "fawkes-rg"
    storage_account_name = "fawkestfstate01"
    container_name       = "tfstate"
    key                  = "azure/infra-azure-argocd.tfstate"
    use_azuread_auth     = true
  }
}
