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

# Adopter root 2 of 2: Argo CD on the cluster root 1 built, from the same tagged Fawkes release
# (ADR-044, #2353). Keep the `?ref=` equal to the one in ../aks. Argo CD then reconciles the rest
# of the platform from the root Application in your GitOps repo.
#
# Limit: v0.3.165 has no `extra_values_files`, so this installs Argo CD with the module's base
# values only, with no host name, TLS or sign-in. Pass `extra_values_files` once you pin a
# release that has it (v0.3.166 or later; see #2954 for why that tag is not cut yet).
#
# Get a kubeconfig first (az aks get-credentials --file <path>), then pass its path.

terraform {
  required_version = ">= 1.6.0"

  backend "azurerm" {}
}

variable "kubeconfig_path" {
  description = "Path to a kubeconfig for the cluster built by ../aks. Keep it out of git."
  type        = string
}

module "argocd" {
  source = "git::https://github.com/paruff/fawkes.git//infra/terraform/argocd?ref=v0.3.165"

  kubeconfig_path = var.kubeconfig_path
}
