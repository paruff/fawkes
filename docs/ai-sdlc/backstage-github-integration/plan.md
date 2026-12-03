# Plan: give Backstage a GitHub credential to create repos

Part of Goal 5 of [client-scale-delivery](../client-scale-delivery/plan.md), #2354, after
[template-publish-input](../template-publish-input/plan.md). The third scaffold run on AKS rendered the skeleton and then
failed in `publish:github` with "No token available for host: github.com".

## Approach

Add a `github.com` integration to the Application's `appConfig`, put `GITHUB_TOKEN` in `backstage.extraEnvVars`
(the only list the chart reads; the top-level one is ignored), and source it from `backstage-github-credentials`,
an ExternalSecret over OpenBao. The token is a fine-grained PAT that only a person can create and store.
The env var is optional, so a missing Secret cannot stop the portal starting.

## Verification Strategy

- `pytest tests/unit/test_backstage_github_integration.py tests/unit/test_openbao_secrets.py` (red first).
- After the token is stored and Backstage has restarted: the `python-service` task publishes `paruff/python-scaffold-check`.
