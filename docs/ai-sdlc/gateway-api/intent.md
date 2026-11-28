# Intent: replace ingress-nginx with Envoy Gateway

Issue: #2376.

`kubernetes/ingress-nginx` is archived (last release 2026-03-19), so the platform's
entry point gets no further security fixes. The owner chose Envoy Gateway on
2026-11-28: it implements the Gateway API and is not tied to one cloud.

Wanted: every route served through Gateway API resources on Envoy Gateway, and
ingress-nginx removed, with no route lost on the way.

Not wanted: new routing features, a service mesh, or public access to anything
that is not public today. Backstage stays without a public route (#2375).
