# Plan: database, cache and secret resources reach the Deployment (#2718, behaviour 2)

`charts/score-transformer/generator.py` wrote an ExternalSecret with a `TODO` and no data, named a
`vault-backend` SecretStore that does not exist, and never gave the Deployment `DATABASE_URL` or
`REDIS_URL`. This PR implements the names the owner approved on 2026-12-10 in #2718.

- ExternalSecrets use the `openbao` ClusterSecretStore (ADR-037).
- `postgres` and `redis`: the Secret `<app>-<resource>-credentials` gets key `uri` from OpenBao path
  `<namespace>/<app>-<resource>`, the layout `scripts/store-secrets.sh` writes.
- `secret`: one data entry per `properties.keys`, read from the `fawkes.dev/vault-path` annotation.
- A container variable set to `${resources.<name>.connection_string}` (or `.<KEY>` for a secret)
  reads from that Secret under its own name. A resource that no variable refers to reaches every
  container as `DATABASE_URL`, `REDIS_URL` or one variable per key.

Volumes (behaviour 3) and autoscaling (behaviour 4) are separate PRs.

## Verification Strategy

```bash
uv run --no-project --python 3.13 --with pytest --with pytest-asyncio --with pyyaml --with jinja2 \
  --with jsonschema --with hypothesis \
  python -m pytest -q tests/unit/test_score_scenarios.py tests/unit/test_score_generator.py
```

- Red first: with the strict `xfail` removed and five new cases added, 6 tests failed on `main`
  (no `env`, `vault-backend` store, no `data`).
- Green: 33 passed, 2 xfailed (the volume and autoscaling behaviours, still pinned).
- Rendered `templates/golden-path-service/score.yaml` for `staging` and read the Deployment `env`
  and both ExternalSecrets by hand.
- Not verified on a cluster: the `openbao` ClusterSecretStore only admits the `fawkes`,
  `monitoring` and `argocd` namespaces today, so an ExternalSecret in `<team>-<environment>` would
  not sync until that changes (`platform/apps/openbao-secrets/`, out of scope here).
