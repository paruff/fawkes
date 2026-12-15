# Plan: give Argo CD's Dex the memory to start on AKS

Traces to #3052 (Beta B1, epic #1805). After the AKS apply of 2026-12-15 the GitHub sign-in to Argo CD
failed with `dial tcp ...:5556: connect: connection refused`: Dex was Running and Ready but never
listened (no probe, no log output). A restart did not help.

Cause, read from the container's cgroup: `file` memory sat at the 128Mi limit (129.9 MB of 134.2 MB),
`workingset_refault_file` was 5.0 million after about a minute, system CPU was 13.5 s against 0.1 s user,
and the container was CPU-throttled in 606 of 679 periods. The process had no sockets open. The
`argocd-dex rundex` binary is 267 MB, so under the old limit it thrashes its page cache and never starts Dex.

Fix: raise the Dex limits in `infra/azure-argocd/values-aks.yaml` to 512Mi memory and 500m CPU
(requests 256Mi and 50m). This is an `infra/` change: it needs a human reviewer and a CI-gated apply,
not a `kubectl` edit.

## Verification Strategy

- `tests/unit/test_azure_argocd_root.py::test_dex_has_the_memory_to_start` pins the floor (limit at least
  512Mi, request at least 256Mi). Written red first (`128 >= 512`).
- `terraform plan` on `infra/azure-argocd` (the `aks-plan` job): one change, the Helm release's Dex resources.
- After the apply, on `fawkes-dev-aks`: the Dex pod is Ready and `https://argocd.platform.ufawkes.dev/api/dex/.well-known/openid-configuration`
  returns 200; the owner signs in with GitHub and sees only what their team may.
