###############################################
# The live dev cluster, fawkes-dev-aks (westeurope).
#
# Terraform loads this file by itself, so a plain `terraform plan` here targets
# the cluster that exists. Without it, the defaults in variables.tf (eastus2,
# fawkes-rg, fawkes-aks) make the plan replace the cluster.
#
# No secrets here: the repo is public. backup_alert_email is still required;
# pass it with TF_VAR_backup_alert_email or an untracked terraform.tfvars.
# To build a different cluster, delete or edit this file first.
###############################################

location            = "westeurope"
resource_group_name = "fawkes-dev-rg"
cluster_name        = "fawkes-dev-aks"
dns_prefix          = "fawkes-dev"
environment         = "dev"

tags = {
  Project     = "Fawkes"
  Environment = "Dev"
  ManagedBy   = "Terraform"
  Owner       = "platform-team"
  CostCenter  = "Platform"
  Schedule    = "BusinessHours"
}

# Step 2 of #3495: D4as_v6 pools beside the D4ads_v6 ones. The old pools are removed in a later PR.
next_node_pools_enabled = true

# Step 4a of #3495: drop the old D4ads_v6 user pool; userv6 carries the workloads.
legacy_user_pool_enabled = false

# Step 4b of #3495: sysv6 is the default pool; the old D4ads_v6 system pool was deleted with az.
legacy_system_pool_enabled = false
