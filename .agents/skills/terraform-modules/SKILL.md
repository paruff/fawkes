---
name: terraform-modules
description: 'Use when editing Terraform under infra/: variable descriptions, remote state backend, required tags, fmt and validate'
license: MIT
compatibility: opencode
when_to_use:
- editing Terraform files under infra/
- adding a variable, backend or tagged resource
when_not_to_use:
- adding a new provider or module (ask a human first)
- applying changes to a shared environment (use CI)
inputs:
  module_dir:
    type: path
    description: infra/ module being edited
outputs:
  module_dir:
    type: path
    description: module that passes terraform fmt and validate
escalation: Never run terraform apply by hand; if validation needs credentials or a backend that is unavailable, report it and stop
---

# Terraform — Fawkes

## Process

1. Every variable needs `description`. Sensitive vars get `sensitive = true`.
2. Add the backend and tags shown below, then run the validation command at the end.

Backend (KL-01):

```hcl
# AWS
terraform { backend "s3" {
  bucket = var.tf_state_bucket
  key    = "fawkes/aws/terraform.tfstate"
  region = var.region
  dynamodb_table = var.tf_lock_table
  encrypt = true
}}

# Azure
terraform { backend "azurerm" {
  resource_group_name  = var.tf_state_resource_group
  storage_account_name = var.tf_state_storage_account
  container_name       = "tfstate"
  key                  = "fawkes/azure/terraform.tfstate"
}}
```

Tags on everything:

```hcl
tags = { Project = "fawkes", Environment = var.environment, ManagedBy = "terraform" }
```

Validate:

```bash
cd infra/MODULE && terraform fmt -check . && terraform init -backend=false && terraform validate
```
