# Plan: GitHub reaches the Tekton push webhook over HTTPS (#3055, option A)

Owner decision, 2026-12-13: serve the push webhook over TLS. Until now the `github-push-listener`
Ingress answered plain HTTP on the load balancer's bare IP. GitHub signs each delivery, so a forged push is
rejected, but the payload (repo, commit, author) travelled unencrypted. TLS is required before Beta (AC-BETA-04).

## What this PR adds

A second Ingress, `github-push-listener-tls`, in `platform/apps/tekton/eventlistener-github-skeleton.yaml`:
host `hooks.platform.ufawkes.dev`, a `letsencrypt-prod` certificate (secret `github-push-listener-tls`),
`ssl-redirect: "true"`, and the same `/tekton-webhook` route to `el-github-push-listener:8080`. The GitHub
source ranges and rate limits are copied from the existing Ingress, and a test checks they stay equal.

The plain-HTTP Ingress is **kept** for now. Replacing it in one step would end every webhook delivery, and the
nightly golden path, until DNS and the repo webhooks are changed. A follow-up PR removes it after the cutover.

## Cutover (owner)

1. Merge this PR. Argo CD creates the Ingress; cert-manager cannot issue the certificate until step 2.
2. Add a DNS A record `hooks.platform.ufawkes.dev` -> `4.245.53.197` (the ingress-nginx load balancer today).
3. On each golden-path repo (`python`, `java`, `nodejs`, beta-check `-fawkes-path`), Settings -> Webhooks: change the
   payload URL to `https://hooks.platform.ufawkes.dev/tekton-webhook`.
4. Press "Redeliver" on one delivery and check for a green tick.
5. Tell an agent to open the follow-up that removes the plain-HTTP Ingress and records the change.

## Verification Strategy

```bash
python -m pytest -q tests/unit/test_webhook_tls_ingress.py           # 3 tests
kubectl kustomize platform/apps/tekton | grep -c 'kind: Ingress'     # 2: the IP route and the TLS route
# after step 2 (owner), on the cluster:
kubectl -n fawkes get certificate github-push-listener-tls           # READY=True
curl -sI http://hooks.platform.ufawkes.dev/tekton-webhook | head -1  # 308, redirects to https
curl -sI https://hooks.platform.ufawkes.dev/tekton-webhook | head -1 # a response with a trusted certificate
# after step 4: a signed push over HTTPS starts a PipelineRun (paste the run name on #3055)
```

- Red first: the three tests failed on `main` because the Ingress did not exist.
- The TLS route is no wider than the IP route: `test_webhook_host_keeps_the_same_source_ranges_and_rate_limits_as_the_ip_route`.
- Until step 2 the new Ingress serves ingress-nginx's default certificate. That is expected, and nothing depends on it yet.
- Security-sensitive (internet-facing endpoint): needs maintainer review and the owner's DNS and webhook changes.
