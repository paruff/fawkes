# Plan: new python-service repos get the pipeline webhook

Part of Goal 5 of [client-scale-delivery](../client-scale-delivery/plan.md), #2354, after
[backstage-github-integration](../backstage-github-integration/plan.md). A repo scaffolded on AKS
(`paruff/python-scaffold-check`) had no push webhook, so no PipelineRun ever started. The existing
`python-fawkes-path` has one, created by hand.

## Approach

The `python-service` template gets a `github:webhook` step between publish and register. Its URL and secret come from
Backstage's `scaffolder.defaultEnvironment`; the secret is the cluster's `github-webhook-secret` (key `secretToken`),
the one the Tekton listener verifies, read into Backstage through an optional env var. Nobody types it and Git never holds it.
Only `python-service`: the listener may run only `python-fawkes-path-pipeline`, so nodejs and java wait for their pipelines.

## Verification Strategy

- `pytest tests/unit/test_template_webhook.py` (red first, three cases).
- The token behind `backstage-github-credentials` needs the Webhooks read and write permission, or the step fails with a 403.
- After merge: a `python-service` task creates the repo and the webhook, and a push produces a PipelineRun in `fawkes`.
