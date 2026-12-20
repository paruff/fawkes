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

# CI plans and applies this root (terraform-apply.yml); the live release was imported into
# the remote state once, so the first plan is an in-place update, not a recreate.
# The AKS API only allows the owner's LAN address, so the plan and apply jobs run on the
# self-hosted runner `nas` (terraform-apply.yml: aks-plan, aks-apply).
# Never approve an apply whose plan says "to add": the live release must plan as an in-place change (#3049).
# Production call of the shared module by local path. AGENTS.md wants a versioned source;
# the owner approved the exception on #2190 until ADR-044's first release tag exists.
# Then: source = "git::https://github.com/paruff/fawkes.git//infra/terraform/argocd?ref=vX.Y.Z".
module "argocd" {
  source          = "../terraform/argocd"
  kubeconfig_path = var.kubeconfig_path

  extra_values_files = ["${path.module}/values-aks.yaml"]
}
