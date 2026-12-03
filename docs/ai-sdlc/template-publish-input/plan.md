# Plan: stop passing allowedHosts to publish:github

Part of Goal 5 of [client-scale-delivery](../client-scale-delivery/plan.md), #2354, after
[template-repourl](../template-repourl/plan.md). The second scaffold run on AKS rendered the skeleton and then failed:
`publish:github` has `additionalProperties: false` and no `allowedHosts` input.

## Approach

Remove the `allowedHosts` block from the `publish:github` step of the python, nodejs and java templates.
The live action schema (`/api/scaffolder/v2/actions`) shows its other inputs, `repoUrl` and `description`, are valid.

## Verification Strategy

- `pytest tests/unit/test_template_publish_input.py` (red first, all three).
- After merge: the `python-service` task publishes `paruff/python-scaffold-check` and registers it in the catalog.
