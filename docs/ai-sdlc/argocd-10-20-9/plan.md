# Plan: Argo CD chart 10.20.0 to 10.20.9 (Argo CD v3.6.3 to v3.6.6)

Traces to AC-BETA-06 (no high or critical finding in a deployed image), goal #3054 and #3119, epic #1805. The owner
approved this bump on 2026-12-15. Scanned with Trivy (HIGH+CRITICAL, linux/amd64): `argocd:v3.6.3` has 24
findings, `v3.6.6` has 9, none critical in either.

Chart 10.20.9 (published 2026-12-10) is the first with v3.6.6. It is 5 days old, inside ADR-040's 7-day wait for
patch releases, so this is an exception on the owner's approval, not an ADR-040 pass. A newer chart patch exists
(10.20.12, 2026-12-14, same app version); the older one is chosen to keep the gap to the wait small.

This is an `infra/` change: it needs a second human reviewer, and the CI-gated apply needs the `terraform-apply`
approval after the plan is read. AKS gets the version from the default in `infra/terraform/argocd/variables.tf`.

Pins moved together because the pin guard requires one version: the two `variables.tf` defaults, the module README
and `terraform.tfvars.example`, the root README, and `scripts/dev-up.sh` (local
clusters). That is seven files with the inventory row, over the five-file guideline.

## Verification Strategy

- `tests/unit/test_version_pins.py::test_versions_are_pinned_and_agree` went red when only the root default moved
  (it named every other pin) and is green with all at 10.20.9. `test_azure_argocd_root.py` stays green.
- `terraform fmt -check` and `terraform validate` pass for `infra/terraform/argocd`.
- Before the apply: read the plan. Expect one in-place update of the `argocd` Helm release (chart version and image
  tags) and no create or destroy. Argo CD restarts its components, so sign-in and syncs pause briefly.
- After the apply: Argo CD server reports v3.6.6 (`/api/version`), every Application is Synced and Healthy, Dex
  answers (smoke tests in `tests/smoke/test_argocd.py`), and GitHub sign-in works.

The Argo CD CLI (v3.6.3 in `pre-commit.yml` and the root README) is tracked separately in the inventory and is not changed here.
