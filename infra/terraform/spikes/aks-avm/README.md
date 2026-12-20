# Spike: move an AKS cluster from azurerm to the Azure Verified Module

Slice 3 of the Azure module consolidation (KL-04, #2689). Before `fawkes-dev-aks` moves onto
`Azure/avm-res-containerservice-managedcluster` (0.11.0, which manages the cluster with the
azapi provider), this spike proves the move on a throwaway cluster with the same settings.

- `phase-a/` builds a small copy of `infra/azure`'s cluster on azurerm (one node per pool).
- `phase-b/` describes the same cluster through the module, with `moved` blocks. The module's
  own `moved` blocks then carry the state from azurerm to azapi.

**Cost:** two `Standard_D4ads_v6` VMs, a VNet and a standard load balancer, for as long as the
spike runs. Destroy it the same day (step 5).

## Steps

Run these on your machine, signed in with `az login`. State stays local; `*.tfstate`,
`*.tfplan` and `*.tfvars` are git-ignored.

1. In both `phase-a/` and `phase-b/`, create `terraform.tfvars`:

   ```hcl
   subscription_id      = "<your subscription id>"
   authorized_ip_ranges = ["<your public IPv4>/32"] # curl -4 -s ifconfig.me
   ```

2. Build the throwaway cluster:

   ```bash
   cd infra/terraform/spikes/aks-avm/phase-a
   terraform init && terraform apply
   ```

3. Plan the move:

   ```bash
   cp terraform.tfstate ../phase-b/
   cd ../phase-b
   terraform init && terraform plan -out spike.tfplan | tee plan.txt
   ```

   **The spike passes** if the plan shows the cluster and the user pool moving to
   `module.aks...azapi_resource...`, no `must be replaced` and no `will be destroyed` for them.
   An in-place update on the cluster is the finding to read closely: it is a setting the module
   sends differently. Share `plan.txt` on #2689.

4. If it passes: `terraform apply spike.tfplan`, then `terraform plan` again. It should show
   `No changes.` Then change the user pool's `max_count` to 2 and plan once more, to see the
   module update the pool in place.

5. Destroy everything: `terraform destroy` in `phase-b/` (or in `phase-a/` if you stopped
   after step 3). If either fails, `az group delete -n fawkes-spike-aks-rg` removes it all.

## What the result decides

- Pass: slice 3 moves `fawkes-dev-aks` the same way, in its own PR, with the same plan check.
- Fail: slice 3 keeps the cluster on azurerm in our own `kubernetes-cluster` module, and the
  AVM move becomes a separate decision.
