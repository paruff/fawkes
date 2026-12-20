# Plans phase-b with mock providers: catches input or module-validation errors before
# anyone spends money on the throwaway cluster. The real check is the plan against
# phase-a's state (see ../README.md). Run: terraform init -backend=false && terraform test

mock_provider "azurerm" {}
mock_provider "azapi" {}
mock_provider "random" {}

variables {
  subscription_id      = "00000000-0000-0000-0000-000000000003"
  authorized_ip_ranges = ["203.0.113.7/32"]
}

run "plans_the_cluster_and_both_pools_from_the_module" {
  command = plan

  assert {
    condition     = module.aks.name == "fawkes-spike-aks"
    error_message = "the module must keep the phase-a cluster name, or the move becomes a replacement"
  }
}
