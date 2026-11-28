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

variable "subscription_id" {
  description = "Azure subscription ID"
  type        = string
}

variable "tenant_id" {
  description = "Azure tenant ID"
  type        = string
}

variable "location" {
  description = "Azure region for resources"
  type        = string
  default     = "eastus2"
}

variable "kubernetes_version" {
  description = "Kubernetes patch version; step one minor at a time on a live cluster"
  type        = string
  default     = "1.37.1"
}

variable "environment" {
  description = "Environment name (dev, staging, prod)"
  type        = string
  default     = "dev"
}

variable "api_server_authorized_ip_ranges" {
  description = "IP ranges authorized to access AKS API server"
  type        = list(string)
  default     = []
}

variable "enable_spot_node_pool" {
  description = "Add a second, Spot-priced node pool for larger/cheaper burst capacity alongside the regular-priced system pool"
  type        = bool
  default     = false
}

variable "spot_vm_size" {
  description = "VM size for the Spot node pool"
  type        = string
  default     = "Standard_D4s_v3"
}

variable "spot_node_count" {
  description = "Number of nodes in the Spot node pool"
  type        = number
  default     = 2
}

variable "system_zones" {
  description = "Availability zones for the system node pool (null = Azure auto-selects)"
  type        = list(string)
  default     = null
}

variable "enable_user_node_pool" {
  description = "Add a regular-priced, untainted user node pool for normal workloads"
  type        = bool
  default     = false
}

variable "user_vm_size" {
  description = "VM size for the user node pool"
  type        = string
  default     = "Standard_B2ms"
}

variable "user_node_count" {
  description = "Number of nodes in the user node pool"
  type        = number
  default     = 2
}

variable "user_zones" {
  description = "Availability zones for the user node pool (null = Azure auto-selects)"
  type        = list(string)
  default     = null
}

variable "spot_zones" {
  description = "Availability zones for the Spot node pool (null = Azure auto-selects)"
  type        = list(string)
  default     = null
}
