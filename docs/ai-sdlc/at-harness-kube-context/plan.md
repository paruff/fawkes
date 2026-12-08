# Plan: run the E1 acceptance tests against any cluster without switching context

Issue: [#2903](https://github.com/paruff/fawkes/issues/2903). Running the E1 suite against `k3s-lan` silently tested
`fawkes-dev-aks` instead. `validate-plane-cluster.sh` (AT-E1-001) ran `az aks get-credentials --overwrite-existing`,
which made AKS the current context, so every later target ran against AKS. `validate-plane-platform-e2e` (E1-012)
calls AT-E1-001 first, so on any other cluster E1-012 could report a false PASS.

- AT-E1-001 tests the current context and never fetches credentials. On AKS it checks that the context's API server
  is the named cluster's FQDN and fails with the fix if it isn't. The platform is detected from AKS node labels
  (`--platform aks|other` overrides). Off AKS, the Azure-only checks are reported as SKIP with the reason and are not
  counted.
- `make <target> KUBE_CONTEXT=<context>` runs against that context through a one-context kubeconfig, and stops if the
  context does not exist rather than falling back to the current one.

## Verification Strategy

- `tests/bats/unit/test_validate_plane_cluster.bats` (stubbed `az`/`kubectl`): written first and red on the old
  script, green now. Covers: no `get-credentials` on or off AKS; SKIP and no `az` calls off AKS; a context pointing at
  another cluster fails and names it; a matching context passes; `--platform aks` forces the AKS checks; an unknown
  `KUBE_CONTEXT` stops `make`.
- Live, 2026-12-08: `make validate-plane-cluster KUBE_CONTEXT=fawkes-dev-aks` gives 13/13 PASS (unchanged, not
  weakened). With `KUBE_CONTEXT=k3s-lan`: 3 SKIP, 8 PASS, 2 real failures (system pods, resource limits). The
  caller's current context was `fawkes-dev-aks` before and after.
