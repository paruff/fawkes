# Plan: remove the plain-HTTP webhook route (#3055)

Follow-up to [webhook-tls](../webhook-tls/plan.md). The owner changed the golden-path webhooks to
`https://hooks.platform.ufawkes.dev/tekton-webhook` and redelivered one: green tick, and PipelineRun
`python-fawkes-path-kjhhg` started (2026-12-13). The certificate `github-push-listener-tls` is Ready.

This PR deletes the Ingress `github-push-listener`, the route on the load balancer's bare IP over plain HTTP, from
`platform/apps/tekton/eventlistener-github-skeleton.yaml`. Argo CD's `prune: true` removes it from the cluster on
sync. The TLS Ingress, already carrying the GitHub source ranges and rate limits itself, is the only way in.

Tests: the tests that compared the TLS route with the IP route or looked for the route without a host now describe
the end state (one Ingress, on the named host, with `ssl-redirect`, the allowlist and the limits).

**Backstage.** `platform/apps/backstage/backstage-application.yaml` gave every scaffolded repo
`webhookUrl: http://4.245.53.197/tekton-webhook`, which the removal would have broken for new repos. The owner
approved changing it (2026-12-13) and asked for it to be a template value, because Fawkes is meant to be deployed
by others on other clouds and Git hosts (GitHub and Azure, GitLab and AWS, ...). So the Application now reads
`${TEKTON_WEBHOOK_URL}`, an optional env var from ConfigMap `platform-endpoints` key `tekton-webhook-url`. This
deployment's value is the one small file `platform/apps/backstage/platform-endpoints.yaml`; an adopter replaces it
in their fork or patches it from an overlay. If the ConfigMap is missing the portal still starts, and templates
create a webhook with no URL, which fails visibly instead of silently pointing at the wrong place.

Left alone, and also per deployment: the host `hooks.platform.ufawkes.dev` in the Tekton Ingress, which an adopter
must change to their own DNS name. It is a separate follow-up.

Not covered: `nodejs-fawkes-path` has no webhook at all and `scaffold-check-fawkes-path` still points at the old URL.
Once this merges, any webhook still on `http://<IP>/tekton-webhook` stops delivering.

## Verification Strategy

```bash
python -m pytest -q tests/unit/test_webhook_tls_ingress.py tests/unit/test_webhook_runs_golden_path.py tests/unit/test_template_webhook.py
kubectl kustomize platform/apps/tekton | grep -c 'kind: Ingress'          # 1
# after merge and sync:
kubectl -n fawkes get ingress                                              # no github-push-listener, only -tls
gh api repos/paruff/python-fawkes-path/hooks --jq '.[].config.url'         # https://hooks.platform.ufawkes.dev/...
```

- Red first: the two end-state tests failed while the IP route existed, and four Backstage tests failed
  while the URL was hardcoded (commit order shows both).
- Security-sensitive (internet-facing endpoint): maintainer review.
