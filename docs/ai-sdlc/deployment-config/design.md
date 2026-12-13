# Deployment configuration — design note (#3076)

Companion to [ADR-045](../../adr/ADR-045-deployment-config-in-adopter-repo.md). Proposed, not yet
accepted. It answers the four questions the goal asked.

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
self-hosted rule; 3079 on `gitHost.kind`; 3080 and 3081 on the schema. Each should cite
ADR-045 once it is Accepted.
