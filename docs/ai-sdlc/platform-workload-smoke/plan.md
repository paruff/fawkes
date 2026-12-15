# Plan: smoke tests for the remaining platform workloads

Step 3 (second batch) of #3113, epic #1805, AC-BETA-01 and 05. Builds on `docs/ai-sdlc/platform-service-smoke/plan.md`
(PR #3135), which this branch is stacked on. The 2026-12-15 inventory listed 21 workloads no smoke test named; the
first batch covered OpenBao, External Secrets, cert-manager and Rollouts.

`tests/smoke/test_platform_workloads.py` covers the rest that are not AKS-managed:

- Fully Ready (replicas equal ready replicas, above zero): Tekton events controller, pipelines webhook, triggers webhook
  and remote resolvers; CloudNativePG operator; Weaviate; transformers-inference; Chaos Mesh controller manager,
  dashboard and DNS server; the ingress default backend.
- Content: the Tekton EventListener is Ready; every CloudNativePG Cluster reports "Cluster in healthy state";
  Weaviate's `/v1/.well-known/ready` answers 2xx through the service proxy; the Chaos Mesh dashboard serves its HTML page.

Not covered here: `smart-alerting` (its own check belongs with that service), the `chaos-daemon` DaemonSet, and `openbao`'s
internals beyond the seal check already in #3135.

## Verification Strategy

- Run read-only against `fawkes-dev-aks` on 2026-12-15: 15 passed. These tests were written after reading the live
  state, so they were green on first run; the red proof that a broken service fails the job is step 5 of #3113
  (throwaway cluster) and was not done here.
- Workload names come from the same inventory, so a rename or removal fails the test by name.
