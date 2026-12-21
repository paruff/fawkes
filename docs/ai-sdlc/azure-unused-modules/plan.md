# Plan: remove the unused Azure modules (KL-04 slice 6)

Slice 6 of the Azure module consolidation (`docs/ai-sdlc/azure-module-consolidation/plan.md`).
After slice 3 (#3349, #3405) the live `fawkes-dev-aks` is built from `resource-group`,
`network`, `backup`, `dns` and Microsoft's AKS Azure Verified Module; the owner applied it and
the next plan said `No changes.` on 2026-12-21. The owner chose to delete the modules nothing
uses, with their tests, on 2026-12-21.

## Change

- Removes `infra/terraform/modules/azure/{aks,vnet,kubernetes-cluster}`, their examples
  (`modules/azure/examples/{aks,vnet}`) and `infra/terraform/examples/azure-complete-new`, the
  only caller of `kubernetes-cluster`.
- Removes the six Terratest checks that validated only those: four in
  `tests/terratest/azure_new_modules_test.go` and `azure_kubernetes_cluster_new_test.go`.
- Rewrites `infra/terraform/modules/azure/README.md` for the modules that remain, updates
  `infra/terraform/modules/README.md`, marks `REFACTORING.md` as superseded, marks KL-04
  resolved and fixes the version-currency inventory row.
- Leaves `examples/adopter/aks/main.tf.example`, which pins the removed modules at tag
  v0.3.167 and so keeps working; a follow-up PR moves it onto the network module and the AKS
  Azure Verified Module. Leaves `tests/unit/test_terraform_apply_root_selection.py` and the
  plan workflow's path rules, which use the old module path only as a sample path.

## Verification Strategy

- `git grep` finds no remaining reference to the removed paths outside archives, plan
  history, the adopter example (follow-up) and the sample path in the plan-selection test.
- `terraform validate` passes for `infra/azure` and the remaining examples (`database`,
  `storage`); `terraform test` in `infra/azure` passes 8 of 8; `go vet` passes for
  `tests/terratest`.
- CI's Terraform Plan for `infra/azure` shows `No changes.` apart from the known CI-identity
  baseline, since `infra/azure` never used the removed modules.
