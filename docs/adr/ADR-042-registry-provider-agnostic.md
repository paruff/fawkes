# ADR-042: Use any OCI registry; make Harbor an optional self-hosted deployment

> **Status:** Accepted
> **Date:** 2026-12-08
> **Author:** AI-assisted, approved by Phil Ruff (decision on #2634)
> **DORA Capability:** Cap 6: Quality internal platforms
> **Dojo Module:** not applicable

## Context

AT-E1-009 was written for Harbor, but Harbor was never deployed on `fawkes-dev-aks`; its
manifests are parked in `platform/apps-deferred/harbor/`. The Tekton golden path already pushes
to `ghcr.io`, and adopters run on Azure, AWS or GitLab, each of which has its own managed
registry. Harbor costs AKS resources and overlaps with the Trivy scanning that already runs in
the pipeline. #2634 asked for a decision: deploy Harbor, or retire the test.

## Decision

Fawkes will treat the container registry as any OCI Distribution-compliant registry chosen by
the adopter (ghcr, ACR, ECR, GitLab, Harbor or another), and will offer Harbor only as an
optional self-hosted deployment.

## Rationale

- The registry is reached only through the standard OCI/Docker Registry v2 API and
  `docker push`/`pull`, so one check (`scripts/validate-plane-registry.sh`) covers every provider.
- A managed registry costs no cluster capacity, while Harbor needs its own database, storage
  and upgrades.
- Image scanning (Trivy) and signing (cosign) already run in the Tekton pipeline, so Harbor's
  built-in scanning would duplicate it.
- Adopters keep the registry their cloud or Git host already gives them.

## Consequences

**Positive:**

- AT-E1-009 passes on any provider (`make validate-plane-registry`, verified against ghcr).
- No registry workload runs on the dev cluster.

**Negative:**

- Running Harbor needs extra work: move `platform/apps-deferred/harbor/` into `platform/apps/`,
  store its credentials in OpenBao, and run `make validate-plane-registry-harbor`.
- Registry features beyond the v2 API (replication, quotas, built-in scanning) depend on the
  provider and are not checked by the plane test.

**For agents:**

- Agents must use only the OCI Distribution API and `docker`/`oras` commands for registry
  checks and pipeline steps, never one provider's API, unless the code is inside a
  provider-specific extra such as `validate-plane-registry-harbor.sh`.
- Agents must not hardcode a registry host; read it from `REGISTRY` (or the pipeline parameter).
- Agents must not move Harbor out of `platform/apps-deferred/` without a new ADR or owner
  approval.

## Alternatives Considered

| Option | Why Rejected |
| --- | --- |
| Deploy Harbor as the platform registry | Costs cluster resources and duplicates Trivy scanning, and it ties adopters to a self-hosted registry when their cloud already provides one. |
| Retire AT-E1-009 and the Harbor checks | Leaves the registry plane untested; the provider-agnostic check is cheap and passes today. |

## Implementation

- [x] Provider-agnostic `validate-plane-registry` (AT-E1-009) → #2650
- [x] Harbor checks kept as `validate-plane-registry-harbor` → #2650
- [x] `docs/ARCHITECTURE.md` registry entries now read "any OCI registry" → this PR
