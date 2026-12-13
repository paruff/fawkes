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

### Policies tied to ingress-nginx

Four Kyverno policies and one deferred manifest name the `ingress-nginx`
namespace or class by hand. Each is its own change, in the step below; none of
them is fixed by moving a route.

| File:line | What it does today | What replaces it | Step |
|---|---|---|---|
| `platform/policies/generation-policies.yaml:45,67,88` | generates `default-deny-with-exceptions` per namespace; its ingress rule allows only the namespace labelled `ingress-nginx`, so tenant pods are unreachable from Envoy Gateway | allow `kubernetes.io/metadata.name: envoy-gateway-system` in the generated policy's `ingress.from` and drop the `ingress-nginx` selector. `synchronize: true` is already set, so Kyverno rewrites already-generated policies; confirm on the cluster | 3, before the first tenant route moves |
| `platform/policies/generation-policies.yaml:142,200` | excludes `ingress-nginx` by name from the Namespace match for the NetworkPolicy and ResourceQuota generators, so that namespace never gets either | nothing; drop the name once the namespace is gone | 5 |
| `platform/policies/mutation-policies.yaml:214` | `set-default-ingress-class` mutates every new Ingress to `ingressClassName: nginx` | keep it while any Ingress remains, then delete the rule with the controller. Envoy Gateway serves `HTTPRoute`, not `Ingress`, so there is nothing to point it at | 5 |
| `platform/policies/mandatory-security.yaml:217` | excludes `ingress-nginx` from the host-port validation by namespace name | drop the entry; add `envoy-gateway-system` only if the gateway needs the exemption | 5 |
| `platform/apps-deferred/eclipse-che/network-policies.yaml:57,133` | deferred; Che's policies let traffic in from `ingress-nginx` | note only: when Che is un-deferred it must allow `envoy-gateway-system` | deferred |

## Approach

1. Install Envoy Gateway (1.10.0, 2026-11-06, at time of writing) as one Argo CD
   Application with a pinned chart, **beside** ingress-nginx. It gets its own
   load balancer IP. First confirm 1.10 supports the cluster's Kubernetes version.
2. One shared `Gateway`; one `HTTPRoute` per service, next to that service's
   manifests.
3. Move routes one at a time. Start with `argocd-server`: it works today, so a
   failure is visible. Move the webhook last and update its URL in GitHub. The
   generated-NetworkPolicy change in the table above lands in the first PR that
   moves a tenant route: until it does, the tenant pods cannot be reached from
   the new gateway.
4. Then move templates, `score-transformer` and cert-manager (Gateway solver).
5. Remove ingress-nginx only when no Ingress object remains, and close the
   version exception in the inventory. The three policy entries marked step 5
   go in the same PR.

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

For the policies, on a cluster with Kyverno:

- a tenant namespace's generated `default-deny-with-exceptions` allows ingress
  from `envoy-gateway-system` and no longer from `ingress-nginx`, a request
  through the new gateway reaches the pod, and a request from any other
  namespace is still denied;
- after the mutation rule is removed, a newly created Ingress in a scratch
  namespace has no `ingressClassName`, and the Ingresses that remain still work.

Rollback is pointing the hostname (or webhook URL) back at the ingress-nginx IP,
which keeps running until step 5.
