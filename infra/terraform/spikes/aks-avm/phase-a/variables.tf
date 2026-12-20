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

# Shared by phase-a and phase-b (phase-b/variables.tf is a link to this file).

variable "subscription_id" {
  description = "Azure subscription for the throwaway spike cluster"
  type        = string
}

variable "location" {
  description = "Azure region for the spike (the live cluster runs in westeurope)"
  type        = string
  default     = "westeurope"
}

variable "name_prefix" {
  description = "Prefix for every spike resource, so nothing collides with fawkes-dev"
  type        = string
  default     = "fawkes-spike-aks"
}

variable "kubernetes_version" {
  description = "Kubernetes version, the same as infra/azure"
  type        = string
  default     = "1.37.1"
}

variable "vm_size" {
  description = "VM size for both pools, the same as infra/azure"
  type        = string
  default     = "Standard_D4ads_v6"
}

variable "authorized_ip_ranges" {
  description = "CIDRs allowed to reach the API server, e.g. your own IP as x.x.x.x/32"
  type        = list(string)

  validation {
    # AKS takes IPv4 ranges only; curl ifconfig.me can answer with IPv6 (use curl -4).
    condition     = alltrue([for r in var.authorized_ip_ranges : can(regex("^\\d{1,3}(\\.\\d{1,3}){3}/\\d{1,2}$", r))])
    error_message = "authorized_ip_ranges must be IPv4 CIDRs like 203.0.113.7/32 (get yours with: curl -4 -s ifconfig.me)."
  }
}

variable "tags" {
  description = "Tags for every spike resource"
  type        = map(string)
  default = {
    Project   = "Fawkes"
    Purpose   = "aks-avm-spike"
    ManagedBy = "Terraform"
  }
}
