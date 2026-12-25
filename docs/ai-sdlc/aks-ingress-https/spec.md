# Spec: HTTPS by default on the ingress controller

**Issue:** #2854. **Intent:** [intent](intent.md). **Status:** decisions D1, D2 and D4 approved by the owner on 2026-12-25
(in chat); D3, D5 and this text await review in the PR. Status lives on the suite board, not here.

## What was observed (2026-12-25, read-only)

| Fact | Evidence |
| --- | --- |
| The redirect and HSTS are off in the controller's settings | ConfigMap `ingress-nginx/ingress-nginx-controller` on `fawkes-dev-aks`: `ssl-redirect: "false"`, `hsts: "false"` |
| The four platform hosts already redirect | `http://` to `argocd`, `backstage`, `grafana` and `hooks` under `platform.ufawkes.dev` returns 308 to `https://`; each Ingress sets `ssl-redirect: "true"` |
| Three of the four send no HSTS header | Only Backstage sends one, from the app |
| Both settings are on in nginx's own defaults, and the redirect applies only to hosts with a certificate | ingress-nginx `controller-v1.15.1`, `configmap.md` |
| Argo CD on k3s-lan is plain HTTP on purpose | Its Ingress has no `tls` and sets `ssl-redirect: "false"` |
| The ServiceMonitor exists on AKS (#3031) | `kubectl -n ingress-nginx get servicemonitor`; the strict xfail that also asks for an HPA hides it |
| Azure probes the node's health port, not the app | The Service has `externalTrafficPolicy: Local`, for which cloud-provider-azure uses `healthCheckNodePort` |
| The controller is nearly idle | `right-size-requests/evidence.md`: CPU peaked at 4m of the 100m requested |
| Nothing deploys `values-azure.yaml` | The Application uses inline values only |

## Decisions

| ID | Question | Answer | Who |
| --- | --- | --- | --- |
| D1 | Where does the change go? | In the shared Application, for every cluster. These are nginx's defaults, not values for one environment. It edits an Argo CD `Application` | Owner, 2026-12-25 |
| D2 | Keep the health-probe and autoscaling checks? | No. Azure doesn't use the probe path for this Service, and the controller doesn't need an HPA | Owner, 2026-12-25 |
| D3 | HSTS strength | `max-age` one day and no subdomains, then one year after a clean week. Browsers remember HSTS, so a mistake must expire quickly | Claude Code, for review |
| D4 | Golden-path TLS and the snapshot class | Their own issues, #3732 and #3733 | Owner, 2026-12-25 |
| D5 | Turn on `force-ssl-redirect`? | No. It would also redirect hosts that have no certificate, such as Argo CD on k3s-lan | Claude Code, for review |

## Acceptance criteria

| ID | Passes when | test_type | Evidence |
| --- | --- | --- | --- |
| AC1 | The Application sets `ssl-redirect` and `hsts` to `"true"`, `hsts-max-age` to `"86400"`, `hsts-include-subdomains` to `"false"`, and leaves `force-ssl-redirect` at `"false"` | unit | CI run |
| AC2 | The ConfigMap on AKS holds the same values, and the ServiceMonitor exists; neither check is an xfail | live-system | AKS smoke run |
| AC3 | Each of the four hosts redirects HTTP to HTTPS and sends an HSTS header | live-system | `curl` output on #2854 |
| AC4 | A push to a golden-path repo still starts a PipelineRun | live-system | PipelineRun name on #2854 |
| AC5 | Argo CD on k3s-lan still answers over HTTP without a redirect | live-system | `curl` status on #2854 |
| AC6 | No file outside `docs/archive/`, `docs/ai-sdlc/` and `CHANGELOG.md` mentions `values-azure.yaml` | unit | CI run |
| AC7 | After a clean week, `hsts-max-age` is `"31536000"` | unit | CI run |
