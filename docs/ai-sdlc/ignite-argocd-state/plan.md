# Plan: one Argo CD Terraform state per cluster in ignite

`scripts/ignite.sh` installs Argo CD on every cluster through `infra/terraform/argocd`, but gave
every non-AKS cluster the same `default` workspace. The LAN k3s and a minikube or kind cluster
updated from the same machine therefore overwrote each other's state (owner asked for the fix,
2026-12-20).

Each non-AKS cluster now gets `ctx-<kube context>`; AKS keeps `aks-<region>`. A new workspace starts
empty, so when the cluster already runs the Argo CD Helm release, ignite imports it into the
workspace before planning (state only, no cluster change) and stops if it cannot check or import.
The old `default` workspace is left untouched; the module README says how to retire it with
`terraform state rm`, never `destroy`.

## Verification Strategy

- `bats tests/bats/unit/test_ignite_argocd_state.bats`: workspace names per cluster and context,
  the fallback without a context, import only into an empty workspace on a cluster that has the
  release, no import otherwise, and a stop on an import or kubectl error.
- `tests/bats/unit/test_ignite_azure.bats` and `test_ignite_safety.bats` still pass.
- On the owner's next ignite run on k3s-lan: the log shows the import, and the plan updates the
  release in place with no create or destroy of `helm_release.argocd`.
