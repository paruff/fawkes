# ADR-045: Deployment choices live in one config file in the adopter's own repo

> **Status:** Accepted
> **Date:** 2026-12-13
> **Author:** AI-assisted, accepted by Phil Ruff on 2026-12-24 (design step of #3076)
> **DORA Capability:** Cap 6: Quality internal platforms
> **Dojo Module:** not applicable

## Context

Fawkes is meant to be deployed by others, on other clouds and Git hosts, choosing which
services to run as SaaS and which to self-host. Today each choice is written into this repo:
the DNS domain `platform.ufawkes.dev`, GitHub as the Git host, Azure resources, GHCR and
OpenBao. ADR-044 already says adopters pin a Fawkes release tag from repos they own, not a
fork, and ADR-042 already treats the registry as the adopter's choice. #3075 moved the
Backstage webhook URL into `platform/apps/backstage/platform-endpoints.yaml`, the first
example of a per-deployment value. A single place for these choices is missing.

## Decision

We will collect every per-deployment choice in one schema-validated file,
`fawkes.config.yaml`, stored in the adopter's own deployment repo, and render the values
that `platform/`, `infra/` and Argo CD consume from it before deploy time.

## Rationale

- ADR-044 has adopters consume tagged releases from their own repos. A config file inside the
  Fawkes repo would force a fork, or put one adopter's values in everyone's release.
- GitOps stays the source of truth: the file and its rendered output are committed in the
  adopter's repo and reconciled by Argo CD and CI-gated Terraform. Nothing is templated live
  in the cluster.
- One file with a versioned schema can be validated before anything is applied, so a wrong
  domain or a missing secret path fails in CI, not on the cluster.
- It is a two-way door: the file has a `schemaVersion`, and the renderer is the only reader,
  so the storage place or the format can change later without touching `platform/apps/`.

## Consequences

**Positive:**

- An adopter changes cloud, Git host, domain or a SaaS-or-self-hosted choice in one file.
- This deployment (GitHub and Azure) becomes the first adopter and the worked example.

**Negative:**

- A renderer, a validator and a schema must be built and kept in step with the apps (#3077
  and #3078), and each hardcoded value has to be moved out one by one.
- Two repos to look at for an adopter: Fawkes (pinned tag) and their deployment repo.

**For agents:**

- Agents MUST NOT add a new hardcoded domain, Git host, cloud region, registry or secret-store
  address to `platform/`, `infra/`, `services/` or `templates/`. Add a key to the schema and read it.
- Agents MUST NOT put a secret value in `fawkes.config.yaml`. It holds OpenBao paths only.
- A service whose `mode` is `saas` or `disabled` MUST NOT get an Argo CD Application; only
  `self-hosted` services are deployed.
- Per-deployment values still follow the existing rule: overrides, never base `values.yaml`.

## Alternatives Considered

| Option                                                          | Why Rejected                                                                                       |
| --------------------------------------------------------------- | -------------------------------------------------------------------------------------------------- |
| Config file in `platform/` of the Fawkes repo                   | Adopters would need a fork; one deployment's values would ship in every release (contradicts ADR-044). |
| Terraform variables in `infra/` only                            | Covers cloud and DNS but not Argo CD apps, Backstage or the Git host; leaves two sources of truth.     |
| Helm values and Kustomize patches by hand per adopter           | No validation, and the SaaS-or-self-hosted choice has nowhere to live; this is the current state.     |
| Runtime templating in the cluster (for example a config operator) | Hides the real desired state from Git and adds a controller to run; breaks "GitOps is the source of truth". |

## Implementation

- [ ] Design note, worked example, schema outline: `docs/ai-sdlc/deployment-config/design.md` (this PR)
- [ ] JSON Schema and validator → #3077
- [ ] Renderer: tfvars, Helm and Kustomize overlays, Argo CD ApplicationSet list → #3078
- [ ] Second Git host (GitLab) for the golden path → #3079
- [ ] Guided command that writes the file → #3080
- [ ] Example configs and adopter how-to → #3081
- [ ] If accepted: add the three "For agents" rules to `AGENTS.md` §5 (needs maintainer approval,
      not edited in this PR)
