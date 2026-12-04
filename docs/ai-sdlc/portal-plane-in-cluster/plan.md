# Plan: portal plane validator tests Backstage in-cluster

Traces to paruff/fawkes#2629 and #2636. Backstage deliberately has no public
ingress (#2375) and its image has no `curl`, so the validator's in-pod curl and
`.items` parsing could never pass. It now port-forwards the service and reads the
catalog with the `backstage-plane-token`, checks readiness at
`/.backstage/health/v1/readiness`, reads TechDocs from the effective config, and
asserts that no ingress exposes Backstage (owner-approved; revisit with #2375).
The PostgreSQL check now reflects what Backstage really uses.

## Verification Strategy

- Red (observed): 8 of 11 checks failed on `fawkes-dev-aks`.
- Green (observed): catalog templates and components, health, performance, TechDocs
  and ingress posture pass via the port-forward.
- Still failing by design, not weakened: PostgreSQL (fixed by the platform PR that
  wires `backend.database`) and GitHub OAuth (needs a human to create the OAuth app).
- `shellcheck`, `shfmt` via pre-commit.
