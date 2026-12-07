# Plan: let roots own Terraform provider versions

Infra roots (`infra/aws`, `infra/azure`) declare exact provider pins because
Dependabot rewrites them there. A child module that also pins exactly makes the
module tree unsatisfiable: two `= x.y.z` constraints on one provider have an
empty intersection, and `terraform init` fails with

```
no available releases match the given constraints 3.5.0, 3.6.0
```

That is what broke PR #2796 (`hashicorp/kubernetes` 3.5.0 → 3.6.0 in
`infra/aws`): its only caller path includes
`infra/terraform/modules/aws/eks-namespace`, which pinned 3.5.0.

The next bump hit the same module's other pin: PR #2798
(`hashicorp/aws` 6.73.0 → 6.74.0) failed with
`6.73.0, 6.74.0`. Both providers in that module now constrain instead of pin.

Rule: a root pins, a reusable child module constrains. Other modules are left
alone until a bump touches them.

## Verification Strategy

- Red first: `terraform init -backend=false -upgrade` in `infra/aws` on the
  pre-fix tree fails with `hashicorp/kubernetes: no available releases match
  the given constraints 3.5.0, 3.6.0` (#2796), and `hashicorp/aws: ... 6.73.0,
  6.74.0` (#2798).
- Green: the same command plus `terraform validate` passes in `infra/aws` and
  in `infra/terraform/modules/aws/eks-namespace`.
- Providers resolve to the version the root pins (kubernetes 3.6.0, aws 6.74.0)
  with the range recorded in the module lock file, hashes for
  darwin/linux/windows.
- No regression elsewhere: `terraform init -backend=false -upgrade &&
  terraform validate` in every `infra/` directory from a `.tf` file, plus
  `terraform fmt -check -recursive infra` and `tflint --recursive`, all clean.
- CI: Terraform Checks and Terraform Plan jobs green on PR #2796 and #2798.
