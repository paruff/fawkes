# Questions for Phil: issue 2718 (SCORE resources, volumes and autoscaling)

Issue 2718 is split into three draft PRs, one per behaviour:

- PR 3231: database, cache and secret values reach the container.
- PR 3232: volume resources are mounted in the Deployment.
- The autoscaling PR: an HPA is generated from the autoscaling extension. This file is on that branch.

Please answer under each question. Nothing below has been checked on a cluster.

## 1. Team namespaces and the openbao ClusterSecretStore (PR 3231)

`platform/apps/openbao-secrets/clustersecretstore.yaml` admits only the `fawkes`, `monitoring` and
`argocd` namespaces. The generator writes ExternalSecrets into `<team>-<environment>`, such as
`my-team-prod`, so the store will refuse them. The issue says not to change
`platform/apps/openbao-secrets/`. Should that be a separate issue, or should the generator use a
different store?

Answer:

## 2. The `secret/` prefix in the golden-path vault path (PR 3231)

`templates/golden-path-service/score.yaml` sets `fawkes.dev/vault-path` to
`secret/my-team/my-service/api-keys`. The store already mounts at `path: secret` (KV v2), so the
remote key may resolve to `secret/secret/...`. I passed the annotation through unchanged. Should the
generator strip a leading `secret/`, or should the template drop it?

Answer:

## 3. A secret resource with no keys (PR 3231)

A `secret` resource with no `properties.keys` gets an ExternalSecret with no `data` entries, which
syncs nothing. Should the generator skip that ExternalSecret, or fail with an error?

Answer:

## 4. The issue's VERIFY command (all three PRs)

The command in the issue fails at collection, because `tests/unit/test_score_generator.py` imports
`hypothesis`. Adding `--with hypothesis` fixes it. Each PR's plan uses the corrected command. Can the
issue text be updated?

Answer:

## 5. ReadWriteOnce volumes with 2 replicas (PR 3232)

PVCs default to `ReadWriteOnce`. The golden path runs 2 replicas, and the HPA can scale to 10. Pods
on different nodes cannot mount the same RWO volume. Should a volume resource default to
`ReadWriteMany`, or should the generator warn when replicas are above 1?

Answer:

## 6. Every container mounts every volume (PR 3232)

Each volume is mounted in every container of the workload, because SCORE has no per-container
volume reference in our spec. Is that the intended behaviour?

Answer:

## 7. Two autoscaling paths (autoscaling PR)

`docs/reference/score-specification.md` and the golden-path template use
`extensions.fawkes.deployment.autoscaling`. The strict xfail test used
`extensions.fawkes.autoscaling`. The generator reads the documented path first and falls back to
the other. Should the fallback stay, or should the test move to the documented path only?

Answer:

## 8. Closing the issue

PRs 3231 and 3232 say "Part of #2718" and the autoscaling PR says "Closes #2718", so the issue
closes only when the last one merges. If you merge them in another order, the issue may close early.
Is that acceptable, or would you rather close it by hand?

Answer:
