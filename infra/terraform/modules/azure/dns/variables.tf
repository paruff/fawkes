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

variable "zone_name" {
  description = "Name of the DNS zone to create (e.g., fawkes.yourdomain.com)"
  type        = string
}

variable "resource_group_name" {
  description = "Name of the resource group that holds the zone and its records"
  type        = string
}

variable "create_records" {
  description = "Whether to create root and wildcard A records for the ingress public IP (needs ingress-nginx deployed)"
  type        = bool
  default     = false
}

variable "ingress_public_ip_name" {
  description = "Name of the public IP that AKS creates for the ingress-nginx LoadBalancer service"
  type        = string
  default     = "kubernetes"
}

variable "node_resource_group" {
  description = "The AKS node resource group, where the ingress public IP lives"
  type        = string
}

variable "tags" {
  description = "Tags to apply to the zone and records"
  type        = map(string)
  default     = {}
}
