# Plan: Envoy Gateway

Intent: [intent](intent.md). Issue: #2376. Amends
[ADR-010](<../../adr/ADR-010: Ingress Controller for Service Access.md>).
Status lives on the project board, not here.

## What uses ingress-nginx today

Read on 2026-11-28 from `fawkes-dev-aks` and `main`.

| Route on AKS | Needs |
|---|---|
| `argocd/argocd-server` | HTTP to the backend (`backend-protocol`), redirect setting |
| `fawkes/github-push-listener` | any host; the GitHub webhook points at the load balancer IP |
| `fawkes/python-fawkes-path` | redirect setting; answered 503 before any change |
| `fawkes/space-metrics` | path rewrite; its pods could not pull their image |

In Git, `ingressClassName: nginx` (or `class: nginx`) is also set by:

- the golden-path templates and `charts/score-transformer`;
- cert-manager issuers, whose HTTP-01 solver uses an ingress;
- SonarQube, Vault and Argo CD Terraform values.

`nginx.ingress.kubernetes.io` annotations in use include body size, timeouts, TLS
redirect, rewrite, backend protocol and CORS. Each needs a Gateway API or Envoy
Gateway policy equivalent. The `python-fawkes-path` Rollout uses no traffic
router, so canaries do not depend on the controller.

## Approach

1. Install Envoy Gateway (1.10.0, 2026-11-06, at time of writing) as one Argo CD
   Application with a pinned chart, **beside** ingress-nginx. It gets its own
   load balancer IP. First confirm 1.10 supports the cluster's Kubernetes version.
2. One shared `Gateway`; one `HTTPRoute` per service, next to that service's
   manifests.
3. Move routes one at a time. Start with `argocd-server`: it works today, so a
   failure is visible. Move the webhook last and update its URL in GitHub.
4. Then move templates, `score-transformer` and cert-manager (Gateway solver).
5. Remove ingress-nginx only when no Ingress object remains, and close the
   version exception in the inventory.

Each step is its own PR. Adding the Application and the chart needs maintainer
review (`AGENTS.md`).

## Open questions

- Which real hostnames and DNS zone will be used? Today's are placeholders.
- Does anything need request rate limits or authentication at the gateway?

## Verification Strategy

On a live cluster, for each route before ingress-nginx stops serving it:

- the `HTTPRoute` is `Accepted` and `ResolvedRefs`;
- the same request returns the same status through the new IP as through the old;
- redirects, rewrites and body-size limits behave as the annotation did;
- for the webhook, a real push starts a PipelineRun.

Rollback is pointing the hostname (or webhook URL) back at the ingress-nginx IP,
which keeps running until step 5.
