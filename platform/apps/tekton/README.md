# Tekton - Golden Path CI/CD

## Purpose

Tekton is Fawkes' CI/CD engine, replacing Jenkins (ADR-036). It runs the
golden-path `Task`/`Pipeline` resources in `platform/apps/tekton/`.

## Namespace

Deployed into `tekton-pipelines`, matching upstream Tekton's own default
namespace for both the Pipelines and Triggers release manifests. Reasoning:

- Tekton ships its own CRDs, a validating/mutating webhook, and a webhook
  cache configmap — cluster-scoped surface that's simplest to reason about
  in its own namespace, matching how `cloudnativepg-system` and `monitoring`
  are already split out from `fawkes` in this repo.
- Keeps RBAC and any `TriggerBinding`/`EventListener` service accounts
  fully isolated from other platform workloads in `fawkes`.
- Matches the upstream Tekton docs/release manifests as-shipped, minimizing
  drift from the release manifests referenced below.

## Deployment

Deployed via a plain-manifest ArgoCD `Application`
(`platform/apps/tekton-application.yaml`), not Helm — `tektoncd/pipeline` and
`tektoncd/triggers` do not publish an official Helm chart, only versioned
release YAML. The pinned release files are vendored in
`platform/apps/tekton/upstream/` and referenced by
`platform/apps/tekton/kustomization.yaml`, which explains why they are not
fetched by URL. Upgrade by replacing the files; do not edit them. They are
excluded from the large-file, license-header and `yamllint` checks.

Since Triggers v0.38.0 the EventListener rejects request bodies over 3 MiB with
`413` (controller flag `-el-max-body-size`). A very large push would not start a
build.

- Tekton Pipelines v1.18.0
  (https://github.com/tektoncd/pipeline/releases/tag/v1.18.0)
- Tekton Triggers v0.38.0, plus its core interceptors bundle (webhook
  signature validation, CEL, GitHub/GitLab/Bitbucket helpers - required
  for the GitHub webhook `EventListener` skeleton, see issue 1660)
  (https://github.com/tektoncd/triggers/releases/tag/v0.38.0)

## Verify

```bash
kustomize build platform/apps/tekton | kubeconform -summary
kubectl get pods -n tekton-pipelines
```

ArgoCD should show the `tekton` Application `Synced`/`Healthy`, with all
`tekton-pipelines-*` and `tekton-triggers-*` controller pods `Running`.

## Human review required

Per `AGENTS.md` section 6 ("Must Ask Before": creating or modifying ArgoCD
`Application` manifests) and this phase's own tracking issues (1659, 1660),
this was drafted by an agent and must not be merged without maintainer
review — flagged explicitly in the PR, not merged as routine.
