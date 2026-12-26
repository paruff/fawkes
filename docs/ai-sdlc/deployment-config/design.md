# Deployment configuration — design note (#3076)

Companion to [ADR-045](../../adr/ADR-045-deployment-config-in-adopter-repo.md), accepted
2026-12-24. It answers the four questions the goal asked.

## Who writes it, and when

The adopter, once, before the first deploy, and again whenever a choice changes. #3080 will add
a guided command that writes it; until then it is written by hand against the schema (#3077).
It is committed in the adopter's own deployment repo. Fawkes itself is its own first adopter:
this deployment's file lives in this repo as the worked example below and the first fixture.

## Where it is stored

In the adopter's repo, next to the Fawkes release tag they pin (ADR-044). The Fawkes repo holds
only the schema, the renderer, an annotated example and the defaults. The renderer's output
(Terraform variables, Helm and Kustomize overlays, and the list of apps for Argo CD) is
committed in the same repo, so Argo CD and CI-gated Terraform apply what Git shows.

## What it contains

```yaml
schemaVersion: v1alpha1          # the renderer refuses unknown versions
deployment: {name, environment}  # for example ufawkes-dev, dev
domain: {base, tlsIssuer}        # platform.ufawkes.dev, letsencrypt-prod
cloud: {provider, region, ...}   # azure | aws | gcp | none; provider-specific block follows
gitHost: {kind, org, ...}        # github | gitlab
registry: {host, org}            # any OCI registry (ADR-042)
secretStore: {kind, ...}         # openbao (ADR-037) or an external one
services:                        # one entry per optional service
  <name>: {mode, endpoint?, secretRefs?}   # mode: self-hosted | saas | disabled
```

Secrets are never values here, only OpenBao paths (`secretRefs`).

## Does SaaS or self-hosted change what gets deployed?

Yes. `self-hosted` renders an Argo CD Application from `platform/apps/<name>`; `saas` renders no
Application but supplies `endpoint` and `secretRefs` to the apps that call it; `disabled`
renders nothing. The renderer writes the list of apps that an ApplicationSet reads, so the
decision is visible in Git.

## Out of scope

- Terraform modules are parameterised by the file, not chosen by it. The cloud selects which
  root under `infra/` the adopter applies; no abstraction layer over clouds.
- Running the renderer in-cluster, or anything that changes the config at runtime.
- Migrating existing hardcoded values: that is #3078 onward, one value per PR.

## Worked example: this deployment (GitHub and Azure)

| Hardcoded today (from #3076) | Config key that supplies it |
| --- | --- |
| Tekton Ingress host `hooks.platform.ufawkes.dev` | `domain.base` with a `hooks.` prefix rule |
| `infra/azure-argocd/values-aks.yaml` Argo CD URL | `domain.base`, `services.argocd.endpoint` |
| Grafana host in `prometheus-application.yaml` | `domain.base`, `services.grafana.endpoint` |
| Ingress allowlist of GitHub webhook IP ranges | `gitHost.kind: github`; the renderer picks the range list for the kind |
| `github-push-listener` EventListener | `gitHost.kind`; one listener skeleton per kind (#3079 adds GitLab) |
| Backstage template `github:webhook` step | `gitHost.kind`; template step chosen per kind |
| `GITHUB_*` secrets | `secretStore` paths in `gitHost.secretRefs` |
| Cert issuer `letsencrypt-prod` | `domain.tlsIssuer` |
| Azure resources in `infra/azure*` | `cloud.provider: azure` selects the root; `cloud.region` and the rest become tfvars |
| Container registry GHCR | `registry.host: ghcr.io`, `registry.org` |
| OpenBao as secret store | `secretStore.kind: openbao` |
| `platform-endpoints.yaml` (done in #3075) | rendered from `domain.base` and `gitHost` |

```yaml
schemaVersion: v1alpha1
deployment: {name: ufawkes-dev, environment: dev}
domain: {base: platform.ufawkes.dev, tlsIssuer: letsencrypt-prod}
cloud: {provider: azure, region: <from infra variables>}
gitHost: {kind: github, org: paruff}
registry: {host: ghcr.io, org: paruff}
secretStore: {kind: openbao}
services:
  sonarqube: {mode: saas, endpoint: https://sonarcloud.io, secretRefs: [fawkes/sonarqube-scan-token]}
  grafana: {mode: self-hosted}
```

## What the linked issues depend on

Issue 3077 depends on the key list above; 3078 on the stored-in-adopter-repo and the
self-hosted rule; 3079 on `gitHost.kind`; 3080 and 3081 on the schema. Each cites
ADR-045.

## Field table (draft for the owner, 2026-12-26)

Draft for #3077, built only from what this note, ADR-045 and issue #3077 already say. A row is
filled in where one of them decides it, with the source cited. Every other cell says
`OWNER:` with the question; a "Suggestion" there is a proposal, not a decision.

General rules already decided:

- Unknown keys are rejected (#3077, CONTEXT: "Reject unknown keys"). The `...` in the outline
  above therefore has to be filled in before the schema can be written.
- No secret values anywhere in the file, only paths (ADR-045, For agents; "Secrets are never
  values here" above).

Path note: #3077 lists `docs/ai-sdlc/deployment-config-schema/` in its BOUNDARIES; this note
and ADR-045 live in `docs/ai-sdlc/deployment-config/`. OWNER: which folder should #3077's docs
use?

| Path | Type | Required? | Allowed values or format | Source | Decision needed |
| --- | --- | --- | --- | --- | --- |
| `schemaVersion` | string | Yes | `v1alpha1` only | Outline: "the renderer refuses unknown versions"; ADR-045 Rationale: "the file has a `schemaVersion`" | None |
| `deployment.name` | string | OWNER | Example `ufawkes-dev` | Outline; worked example | OWNER: required? Any format rule (for example a DNS label, max length)? Suggestion: required, DNS-1123 label |
| `deployment.environment` | string | OWNER | Example `dev` | Outline; worked example | OWNER: required? Free text or a fixed list (dev, staging, prod)? Suggestion: required, free text |
| `domain.base` | hostname | Yes | Example `platform.ufawkes.dev`; hosts are derived from it (`hooks.` prefix, Argo CD, Grafana, `platform-endpoints.yaml`) | Outline; mapping table; #3077 CONTEXT: "Reject ... a missing domain" | None |
| `domain.tlsIssuer` | string | OWNER | cert-manager issuer name, example `letsencrypt-prod` | Outline; mapping row "Cert issuer" | OWNER: required or defaulted? ClusterIssuer only, or a namespaced Issuer too? Suggestion: required, ClusterIssuer name |
| `cloud.provider` | enum | OWNER | `azure`, `aws`, `gcp`, `none` | Outline; mapping row: "selects the root" under `infra/` | OWNER: what does `none` mean (an existing cluster Fawkes does not provision, or no cluster)? Is `gcp` valid in `v1alpha1` when no `infra/gcp` root exists today? Required? Suggestion: required |
| `cloud.region` | string | OWNER | Provider's region name; the worked example has only `<from infra variables>` | Outline; worked example; mapping: "`cloud.region` and the rest become tfvars" | OWNER: required for every provider except `none`? Checked against a per-provider list or free text? What is this deployment's region for the example? |
| `cloud.<provider-block>` | object | OWNER | Undefined | Outline: "provider-specific block follows"; mapping: "the rest become tfvars" | OWNER: key name (for example `cloud.azure`) and its keys. Suggestion: mirror the input variables of the matching `infra/<provider>` root |
| `gitHost.kind` | enum | OWNER | `github`, `gitlab` | Outline; mapping rows (webhook ranges, listener, template step); ADR-045 Implementation: GitLab is #3079 | OWNER: required? Does `v1alpha1` accept `gitlab` before #3079 lands? Suggestion: required |
| `gitHost.org` | string | OWNER | Example `paruff` | Outline; worked example | OWNER: required? For GitLab, may it be a nested group path (`group/sub`)? |
| `gitHost.secretRefs` | list of strings | OWNER | Secret-store paths for the `GITHUB_*` secrets | Mapping row only; not in the outline | OWNER: add to the outline? A list, or a map keyed by purpose (token, webhook secret)? Required? |
| `gitHost.<other>` | undefined | OWNER | Outline has `...` | Outline | OWNER: which other keys, if any (for example a base URL for self-managed GitLab or GitHub Enterprise)? |
| `registry.host` | hostname | OWNER | Any OCI registry, example `ghcr.io` | Outline; ADR-042; mapping row | OWNER: required? Is a port (`host:5000`) allowed? |
| `registry.org` | string | OWNER | Example `paruff` | Outline; mapping row | OWNER: required, or optional for registries without an org level (for example ECR)? |
| `secretStore.kind` | enum | OWNER | `openbao`, or "an external one" (unnamed) | Outline; ADR-037 | OWNER: which external kinds, by what keyword? Required? Suggestion: `v1alpha1` accepts only `openbao` |
| `secretStore.<other>` | undefined | OWNER | Outline has `...` | Outline; ADR-045 For agents names "secret-store address" as a value that must come from the schema | OWNER: key name for the address (and mount, if any), and is it required for `openbao`? |
| `services` | map: name to object | OWNER | "one entry per optional service" | Outline | OWNER: fixed list of names (for example the directories under `platform/apps/`) or any name? What does a service that is not listed get: a Fawkes default ("the defaults" in "Where it is stored") or `disabled`? |
| `services.<name>.mode` | enum | Yes | `self-hosted`, `saas`, `disabled` | Outline (only `endpoint?` and `secretRefs?` are marked optional); "Does SaaS or self-hosted change what gets deployed?"; ADR-045 For agents | None |
| `services.<name>.endpoint` | URL | Optional (outline `?`) | Example `https://sonarcloud.io` | Outline; `saas` "supplies `endpoint` and `secretRefs`"; mapping rows give `services.argocd.endpoint` and `services.grafana.endpoint` for self-hosted apps | OWNER: required when `mode: saas`? Allowed for `self-hosted` (the mapping suggests yes, the example's `grafana` has none)? Rejected for `disabled`? `https` only? Suggestion: required for `saas`, optional for `self-hosted` |
| `services.<name>.secretRefs` | list of strings | Optional (outline `?`) | OpenBao paths, example `fawkes/sonarqube-scan-token` | Outline; "Secrets are never values here, only OpenBao paths"; ADR-045 For agents: "OpenBao paths only" | OWNER: path format (mount included? KV v2 `data/` segment? a pattern to check)? Required for `saas`? |

### Candidate unsupported combinations (each for the owner)

Issue #3077 asks the validator to reject "a combination the design lists as unsupported"; this note
lists none yet. Candidates, none decided:

1. OWNER: `cloud.provider: none` with any service `mode: self-hosted` (#3077's example "a
   self-hosted choice with no cluster to host it"), if `none` means no cluster.
2. OWNER: `mode: saas` with no `endpoint`.
3. OWNER: `mode: disabled` with an `endpoint` or `secretRefs`.
4. OWNER: `mode: self-hosted` for a name with no `platform/apps/<name>` directory, since that is
   what it renders from ("Does SaaS or self-hosted change what gets deployed?").
5. OWNER: `secretStore.kind` other than `openbao` with any `secretRefs`, since ADR-045 says the
   file holds "OpenBao paths only". Or do `secretRefs` become paths in the external store?
6. OWNER: `secretStore.kind: openbao` with `services.openbao` set to `saas` or `disabled`
   (`platform/apps/openbao` exists). Is OpenBao configured under `secretStore`, `services`, or both?
7. OWNER: `services.argocd` set to `saas` or `disabled`. The renderer writes an ApplicationSet
   list, and the outline says `services` holds optional services; is Argo CD one?
8. OWNER: `services.harbor` set to `saas`, since ADR-042 offers Harbor "only as an optional
   self-hosted deployment".
9. OWNER: `cloud.provider: gcp` while no `infra/gcp` root exists.
