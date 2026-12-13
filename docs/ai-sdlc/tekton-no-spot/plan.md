# Plan: Tekton control plane does not tolerate Spot nodes (#2510)

`platform/apps/tekton/kustomization.yaml` patched a Spot toleration
(`kubernetes.azure.com/scalesetpriority=spot:NoSchedule`) onto every Tekton Deployment. That was added on
2026-09-16, when the AKS user pool ran on Spot. Since #2506 the user pool is Regular and Spot is a separate
pool, so the controllers and webhooks could be scheduled on a Spot node and evicted.

The patch and the comment that explains it are removed. Nothing else changes in the rendered output.
Pipeline run pods are out of scope: they need retries before they move to Spot.

Checked read-only on `fawkes-dev-aks` on 2026-12-13: no node carries a Spot priority label (`aks-system-*`,
`aks-user-*` x2), so removing the toleration leaves every Deployment room to run.

## Verification Strategy

```bash
test "$(kubectl kustomize platform/apps/tekton | grep -c scalesetpriority)" -eq 0
python -m pytest -q tests/unit/test_tekton_no_spot_toleration.py tests/unit/test_tekton_app_syncs.py
```

- Red first: on `main` the new test fails (7 Deployments tolerate Spot) and the `grep -c` prints 7.
- The rendered diff before vs after is the toleration and nothing else: `key`, `operator`, `value`,
  `effect` and the `tolerations:` line, 7 times each.
- After merge, Argo CD restarts Tekton once. #2953 (Alpha evidence) is closed, so that is safe.
- On a cluster with a Spot node, no Tekton control-plane pod runs there:
  `kubectl -n fawkes get pods -o wide -l app.kubernetes.io/part-of=tekton-pipelines` shows only Regular nodes.
