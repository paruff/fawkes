# Plan: requests and limits for the Argo CD ApplicationSet controller (#2721)

Every Argo CD component sets CPU and memory requests and limits in the chart values except
`argocd-applicationset-controller`, so it runs best-effort and can be evicted first under pressure.

## Change

Add `applicationSet.resources` to `infra/terraform/argocd/values.yaml` and
`infra/terraform/modules/argocd-helm/values.yaml`, with the same numbers in both. Numbers from observed use: the owner's
`kubectl -n argocd top pod -l app.kubernetes.io/component=applicationset-controller` on 2026-12-21 showed 1m CPU and
62Mi memory.

- Requests: 10m CPU, 96Mi memory (about 1.5 times the observed memory, so normal use never exceeds the request).
- Limits: 200m CPU, 256Mi memory (room for a burst when many ApplicationSets regenerate; the same CPU limit as redis).

Chart version unchanged. The smoke test's `xfail` and exact-list assertion in `tests/smoke/test_argocd.py` stay until
the change is rolled out, as the issue says; removing them is a follow-up.

## Verification Strategy

- `tests/unit/test_argocd_applicationset_resources.py`: red before (2 failed), green after (3 passed). Control: with
  only one values file changed, the files-agree test fails.
- Not run here: the issue's `helm template ... -s templates/argocd-applicationset/deployment.yaml` check, because the
  chart repository is blocked from this environment; CI's argocd render and `terraform plan` cover it. `terraform plan`
  should show only the ApplicationSet controller Deployment changing.
- After rollout: `pytest tests/smoke/test_argocd.py -m smoke`, then remove the `xfail` and the exact-list assertion.

## Progress

- 21 Dec 2026: the follow-up. The 19:50 UTC smoke run on main showed the limits live on k3s-lan (the strict `xfail`
  passed unexpectedly) and not yet on fawkes-dev-aks. The `xfail` and the exact-list test are removed; AKS goes green
  once `infra/azure-argocd` is applied there.
