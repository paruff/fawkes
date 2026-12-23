# Plan: Score workloads use the golden-path namespaces and their OpenBao stores

`charts/score-transformer/generator.py` put every manifest in `<team>-<environment>` (for example
`team-a-dev`) and pointed every ExternalSecret at the ClusterSecretStore `openbao`. That store only
serves `fawkes`, `monitoring`, `argocd`, `kyverno`, `staging` and `prod`, and its role reads all of
`secret/`, so a generated team secret could never sync, and widening the store would let any team
read every platform secret.

The owner chose on 2026-12-23 to follow the golden paths instead: they deploy every service to the
`staging` and `prod` namespaces (`platform/bootstrap/golden-paths-applicationset.yaml`), and each
has its own store, `openbao-staging` or `openbao-prod`, that reads only `secret/staging/` or
`secret/prod/` (`platform/apps/openbao-secrets/environment-stores.yaml`). No new access is granted.

- `--environment` takes only `staging` or `prod`; anything else is refused with the reason.
- The namespace is the environment. The team stays a label.
- ExternalSecrets use `openbao-<environment>`. A login's key is `<environment>/<app>-<resource>`.
- A `secret` resource's `fawkes.dev/vault-path` must start with `<environment>/` (write it as
  `${ENVIRONMENT}/<name>`); any other path is refused, because the store could never read it.
  Without the annotation the path defaults to `<environment>/<app>-<resource>`.
- The golden-path template's example path becomes `${ENVIRONMENT}/my-service-api-keys`, the same
  line as in #3581. `charts/score-transformer/README.md` describes the new namespaces.

Not in this PR: nothing in a pipeline runs the generator yet, and `dev` has no golden-path namespace
or store. The Score spec page is updated in #3581.

## Verification Strategy

```bash
python -m pytest -q tests/unit/test_score_scenarios.py tests/unit/test_score_generator.py
```

- Red first: with the tests changed and the generator not, 9 tests failed (namespaces ended in
  `-<env>`, the store was `openbao`, `dev` was accepted, a secret path outside the environment was
  accepted). The default-path test was added after the implementation.
- Green: all tests in both files pass.
- Not verified on a cluster: the generator is not wired into a pipeline.
