# Plan: HTTPS by default on the ingress controller (#2854)

[Intent](intent.md), [spec](spec.md). Status lives on the suite board. Each batch is one PR, under 400 lines and at most
5 files. Later PRs edit their row here instead of adding a second plan.

| Batch | What changes | Covers | Needs first |
| --- | --- | --- | --- |
| 1 | `ingress-nginx-application.yaml`: the four settings in AC1. A new unit test. `tests/smoke/test_ingress.py`: the two xfails become passing checks for the redirect, HSTS and the ServiceMonitor; the health-probe and HPA assertions go (D2). They run on k3s-lan too, which reads the same Application | AC1 to AC5 | Owner's review: security, and an Argo CD `Application` |
| 2 | Remove `values-azure.yaml` and `validate-azure.sh`, which only fit a deployment nobody runs, and correct the ingress README, the two Azure ingress guides and `test_webhook_runs_golden_path.py`. The last one loses only its assertions on the removed file. Six files, plus this row and AC6's test | AC6 | Batch 1. Owner's OK for more than 5 files, or split the guides out. **Progress:** ships without the two Azure guides (owner, 2026-12-25); they get a separate PR, which removes `docs/azure-ingress-setup.md` from the AC6 test's exemption. To fit the 400-line PR gate it ships as two PRs (owner, 2026-12-26): first `values-azure.yaml` with the README, the webhook test, AC6's test and this row; then `validate-azure.sh`, which adds its check to AC6's test. Both merged on 26 Dec (#3781, #3785). The guides PR points Option B and the advanced settings at the Application's `valuesObject`, drops the script calls, and ends the AC6 exemption; it is in review. Not yet live (unverified) |
| 3 | `hsts-max-age` to one year, in the Application, its unit test and `tests/smoke/test_ingress.py` | AC7 | A clean week after batch 1 |

No more work goes into ingress-nginx after this: it is archived upstream, and #2376 replaces it.

## Risks

- **It reaches AKS and k3s-lan at the next sync.** Both read the same Application. AC5 checks the one LAN host that must stay on HTTP.
- **HSTS outlives a revert.** A browser that saw the header refuses plain HTTP for that host for up to a day, and won't let
  a person click past a bad certificate. All four hosts have certificates from Let's Encrypt today.
- **Certificate renewal uses plain HTTP.** cert-manager's temporary challenge Ingresses set no redirect option, so they
  take the new default. nginx exempts their path: `no-tls-redirect-locations` defaults to `/.well-known/acme-challenge`
  in `controller-v1.15.1`, and this Application doesn't override it.

**Revert:** `git revert` batch 1; Argo CD restores the old settings, and browsers forget HSTS within a day. After batch 3
that takes up to a year, unless the hosts first send `max-age=0`.

## Verification Strategy

Batch 1, before the change. The new unit test must fail on `ssl-redirect` being `"false"`:

```bash
pytest tests/unit/test_ingress_https_defaults.py -q
```

Then, after the change, the same test passes and the rendered chart differs only in the ConfigMap:

```bash
yq '.spec.source.helm.valuesObject' platform/apps/ingress-nginx/ingress-nginx-application.yaml > values.yaml
helm template ingress-nginx ingress-nginx --repo https://kubernetes.github.io/ingress-nginx \
  --version 4.15.1 -n ingress-nginx -f values.yaml
```

Tried on 2026-12-25 with the proposed values: the diff is those four ConfigMap keys and nothing else.

After the merge and sync:

```bash
for h in argocd backstage grafana hooks; do
  curl -s -o /dev/null -w "$h %{http_code} %{redirect_url}\n" "http://$h.platform.ufawkes.dev/"
  curl -sI "https://$h.platform.ufawkes.dev/" | grep -i strict-transport-security
done
gh workflow run aks-smoke-tests.yml
```

Then push to a golden-path repo (AC4) and open Argo CD on k3s-lan (AC5). Batch 1 isn't done until AC2 to AC5 have
evidence on #2854.
