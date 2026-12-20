# Plan: the DNS zone and ingress records come from a shared module

Slice 5 of the Azure module consolidation (KL-04; slice plan in PR #3316), stacked on slice 4
(PR #3318). The owner asked on 2026-12-20 to start and speed up the consolidation.

Change: `infra/azure/dns.tf` is renamed into a new `infra/terraform/modules/azure/dns` (zone,
ingress public IP lookup, root and wildcard A records). `infra/azure/main.tf` calls it with
`count = var.dns_zone_name != null ? 1 : 0`, plus `moved` blocks from the old addresses, and the
root outputs read the module. Root variables don't change. The lookup's explicit
`depends_on` on the cluster becomes an implicit one, through the `node_resource_group` input.

The live cluster has no DNS zone (`dns_zone_name` is unset; CI's plan refreshes no DNS
resource), so on `fawkes-dev-aks` the moves are no-ops. They matter for installs that set a zone.

## Verification Strategy

- Red first: runs `dns_is_off_by_default` and `dns_zone_comes_from_its_module_when_named` in
  `infra/azure/tests/modules.tftest.hcl` failed with "Reference to undeclared module"; after
  the change `terraform test` passes 7 of 7 (mock providers, Terraform 1.15.8). `validate` and
  `fmt` pass.
- CI's Terraform Plan (PR) shows no DNS resource at all and otherwise the same plan as slice 4.
