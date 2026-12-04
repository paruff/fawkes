# Plan: converge cert-manager, datahub, tekton and weaviate ArgoCD apps

**Traces to:** fawkes#2628 | fawkes#2610 (cert-manager webhook selector)

## Changes

1. cert-manager: declare the AKS-injected webhook `namespaceSelector`
   expressions in the Application values (#2610).
2. weaviate: use the chart's flat `registry/repo/tag` keys and a boolean
   `enable_cuda: false` (the string `"0"` rendered `ENABLE_CUDA=1`).
3. datahub: move `sql`, `elasticsearch`, `kafka` and related keys from
   `global.datahub` to `global`, where the chart reads them; `useSSL` is a string.
4. tekton: report `PipelineRun` as Healthy in the ArgoCD config
   (`infra/terraform/argocd/values.yaml`), so a failed CI run does not
   degrade the app. Needs a human `terraform apply` of the argocd release.

5. Follow-up: the weaviate and datahub manifests declared `metadata.namespace:
   fawkes`, but ArgoCD watches Applications in `argocd`, so `kubectl apply` made
   inert duplicates. Set `argocd`, and rebase the weaviate values on the live
   AKS-tuned copy (`storageClassName: default`; the volume claim is immutable)
   plus the two fixes above.
6. Follow-up: datahub's recreated system-update Job was rejected by the API
   server (empty `secretKeyRef` from `elasticsearch.auth`, and the frontend
   Ingress `paths` as a map). Drop the empty auth block; use a string `paths`
   list with a top-level `pathType`.

## Verification Strategy

| Criterion                                   | Evidence                                                        | How                                                         |
| ------------------------------------------- | --------------------------------------------------------------- | ----------------------------------------------------------- |
| weaviate runs without CUDA on a GPU-less node | `helm template` shows `ENABLE_CUDA: "0"` and the MiniLM image   | Render the chart with the Application values                |
| datahub no longer needs `mysql-secrets`     | `helm template` exits 0 with no `mysql-secrets`; uses `db-datahub-credentials` | Render the chart with the Application values |
| cert-manager webhook matches live           | Rendered webhook has the three `namespaceSelector` expressions  | Render the chart with the Application values                |
| Manifests are valid                         | kubeconform and ArgoCD render check pass                        | pre-commit hooks                                            |
| All four apps are Synced + Healthy          | `kubectl -n argocd get applications` shows Synced and Healthy for each | After merge and `terraform apply`, on `fawkes-dev-aks` |
| `kubectl apply` updates the live Applications | `kubectl diff` shows only the two weaviate fixes; server dry-run says `configured` | Run against `fawkes-dev-aks` |
| datahub renders resources the API server accepts | `kubectl apply --dry-run=server` of the rendered chart reports no `Invalid` | Render with the Application values, validate against `fawkes-dev-aks` |
| The artifact chain is intact                | This PR carries this plan with this section                     | The `Artifact Chain` check                                  |
