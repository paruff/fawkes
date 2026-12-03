# Plan: pass repoUrl to the template skeletons

Part of Goal 5 of [client-scale-delivery](../client-scale-delivery/plan.md), #2354. The first scaffold run on AKS
failed while rendering: the skeletons call `values.repoUrl | parseRepoUrl` and the fetch step never passed it.

## Approach

Add `repoUrl: ${{ parameters.repoUrl }}` to the `fetch:template` values of the python, nodejs and java templates.

## Verification Strategy

- `pytest tests/unit/test_template_fetch_values.py` (red first, all three).
- After merge: the Backstage scaffolder task for `python-service` renders, publishes a repo and registers it.
- `port` is still not passed by the nodejs and java templates; it only fills docs text, so it is out of scope here.
