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
# v0.3.166 is the first release these roots can build from; it is not tagged yet (#2954).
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

variable "extra_values_files" {
  description = "Helm values files applied after the module's base values, for your host name, TLS and sign-in."
  type        = list(string)
  default     = []
}

module "argocd" {
  source = "git::https://github.com/paruff/fawkes.git//infra/terraform/argocd?ref=v0.3.166"

  kubeconfig_path    = var.kubeconfig_path
  extra_values_files = var.extra_values_files
}
