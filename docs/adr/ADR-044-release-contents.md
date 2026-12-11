# ADR-044: A Fawkes release is one repo tag that adopters pin from their own repos

> **Status:** Proposed
> **Date:** 2026-12-11
> **Author:** AI-assisted, awaiting approval by Phil Ruff
> **DORA Capability:** Cap 6: Quality internal platforms
> **Dojo Module:** not applicable

## Context

AC-BETA-03 and decision C9: an adopter gets an AKS cluster and the platform from versioned
Fawkes releases, referenced from repos the adopter owns, not from a fork. `release-please`
already cuts one version (`v0.3.165` is the latest tag) for the whole repository, behind the LAN
release gate (`release-gate-lan.yml`). `AGENTS.md` §5 requires production `module` calls to use a
versioned module, not a local path. Nothing yet defines what a release contains or how it is pinned.

## Decision

A Fawkes release is the `vX.Y.Z` git tag that `release-please` creates, plus artefacts built
from that tag and published with the same version:

| Part | What the adopter pins | Where |
| --- | --- | --- |
| Terraform modules | `source = "git::https://github.com/paruff/fawkes.git//infra/terraform/modules/azure/<module>?ref=vX.Y.Z"` | The tag itself |
| Fawkes-authored Helm charts (today only `charts/score-transformer`) | `oci://ghcr.io/paruff/charts/<chart>` at version `X.Y.Z` | Published to GHCR by the release workflow |
| ArgoCD root app | An `Application` in the adopter's GitOps repo whose `source.targetRevision` is `vX.Y.Z` and `path` is `platform/bootstrap` | The tag itself |

Third-party platform charts (Backstage, Prometheus and others) are not republished: the ArgoCD
`Application` manifests in the tag already pin their upstream chart versions, so the tag fixes them.

The adopter owns two repos: an infra repo (module calls plus backend and variables) and a GitOps
repo (the root `Application` plus overrides). Upgrading means a pull request that changes the
version in those repos; `terraform plan` and ArgoCD show the diff before anything changes.

A tag is published only after the existing release gate passes. Published charts and tags are
never moved or overwritten; a bad release is fixed by a new patch version.

## Rationale

- One tag per repo matches what `release-please` already does, so no new versioning tool.
- Terraform and ArgoCD both read a git tag directly, so those two parts need no packaging step.
- Helm charts in an OCI registry give adopters a pinnable, immutable version, and the registry
  is already GHCR (ADR-042).
- Adopters get upgrades as reviewable diffs instead of merging a fork.

## Consequences

**Positive:**

- AC-BETA-03 can be checked: a fresh subscription is built only from `ref=vX.Y.Z` sources.
- `AGENTS.md` §5 (versioned modules) holds for Fawkes's own production calls too.

**Negative:**

- One version for everything means a chart-only fix bumps the Terraform version too.
- Every release needs the LAN gate; a stale gate blocks adopters' upgrades (see #2724, #2903).
- Platform manifests in `platform/` must work from the tag without local edits, so adopter
  settings go in overrides in the GitOps repo.

**For agents:**

- Agents must not reference `main` or a local path from adopter-facing examples or the runbook.
- Agents must not move or delete a published tag or chart version.
- Agents must not change `release-please.yml` or the gate without owner approval.

## Alternatives Considered

| Option | Why Rejected |
| --- | --- |
| Adopters fork Fawkes | Contradicts C9; upgrades become merge work and drift is invisible. |
| Separate tags per module and chart | More release tooling to run and verify, with no adopter asking for it yet. Can be revisited after Beta. |
| Publish Terraform modules to a registry | Extra publishing step; git `ref=` already pins immutably. |
