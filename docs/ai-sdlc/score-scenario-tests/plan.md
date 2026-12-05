# Plan: SCORE BDD feature becomes generator behaviour tests

KL-19. `score-integration.feature` (14 scenarios, two step files, about 1,030 lines) described what a developer's
`score.yaml` becomes. Several steps were conditional ("gap tracked for the transformer") and others only checked that a
file existed, so claims the generator never implemented still passed.

Change: `tests/unit/test_score_scenarios.py` runs the real generator on the golden-path template and on a spec per
scenario and asserts the manifests: Deployment, Service and Ingress with the `score.dev/source` annotation; a limit
changed in score.yaml changes the Deployment; the same file per environment gets its own host and namespace;
postgres, redis and secret resources get an ExternalSecret; a volume becomes a PVC of the requested size (default
1Gi); metrics, security and replica extensions; every container locked down regardless of the spec.

Found, not fixed (each pinned with a strict `xfail`):
1. `${ENVIRONMENT}` is only substituted in the ingress host; the golden-path template's `ENVIRONMENT: "${ENVIRONMENT}"`
   container variable reaches the Deployment verbatim.
2. A postgres/redis resource creates an ExternalSecret with no data mapping (the template says TODO) and the
   Deployment never gets `DATABASE_URL` / `REDIS_URL`, so the resource is unusable.
3. A volume creates a PVC but the Deployment has no `volumes` or `volumeMounts`.
4. `extensions.fawkes.autoscaling` is not implemented: no HorizontalPodAutoscaler is generated.
Also not claimed by any test: the golden-path template's image is `:latest` (a platform rule violation in a
placeholder; left as is).

Not ported: "Vault address matches the Prod environment" (no such output exists), "backwards compatibility with
non-SCORE apps" (no code path), and "SCORE file validation" beyond the existing `test_load_score_*` cases.

## Verification Strategy

- 17 pass, 4 xfail. Mutating the generator and template (ingress host not substituted, PVC size ignored, source
  annotation, runAsNonRoot) failed six tests; restored. Existing `test_score_generator.py` untouched.
