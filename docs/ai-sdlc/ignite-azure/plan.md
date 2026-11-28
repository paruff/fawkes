# Plan: Azure provisioning with no hand steps

Tracks [#2411](https://github.com/paruff/fawkes/issues/2411) (follows #2371).

## Approach

`ignite.sh` stops early on anything it cannot fix safely, and never imports or
deletes a cloud resource the operator did not ask it to.

- Prove state write access (a read passes while a new role is still propagating).
- Check state data access, then resources that exist outside state, before apply.
- Choose the Argo CD Terraform workspace from the target API server.
- Require only deploy tools; never upgrade committed lock files.
- On destroy, let the cluster delete remove the user pool, so no node drain runs.
  Read the state list in full first: a piped `grep -q` fails under `pipefail`.

## Verification Strategy

- `bats tests/bats/unit/test_ignite_azure.bats` (az, terraform and kubectl mocked).
- Live on AKS: `./scripts/ignite.sh --provider azure --dry-run dev` leaves
  `git status` clean and prints the cluster's real names.
- Live on AKS: `destroy`, then a fresh run, with no hand step in either. #2411
  stays open until this passes.
