# Plan: DORA from any pipeline (#3179)

## Objective

A CI/CD tool Fawkes doesn't run, starting with GitHub Actions, sends a CDEvent per deploy, and the DORA rules count
it. The spike ([spike.md](spike.md)) proved the rules side. The owner picked option 2 for the end-to-end run (the
self-hosted `fawkes-lan` runner only) and asked for option 1, an ingress any adopter's CI can reach, as the 1.0 design.

## Tasks (each PR under 5 files)

| # | Task | Depends on |
|---|---|---|
| 1 | The collector turns delta sums into counters (`deltatocumulative` in the metrics pipeline), with a unit test | |
| 2 | A test workflow on `[self-hosted, fawkes-lan]` that port-forwards to the k3s-lan collector and sends one `service.deployed` data point per run. A workflow change, so it needs the owner's approval | 1 on k3s-lan |
| 3 | Check `cdevents_service_deployed_total` moves in k3s-lan's Prometheus, then move the spike's two rules into `dora.yml` with their promtool test in `tests/prometheus/` | 2 |
| 4 | Option 1, after the owner reviews the design below | 3, owner |

## 1.0 design: an OTLP ingress for adopters' CI (option 1)

Not built yet. For the owner to review before task 4.

- **Receiver.** A second OTLP receiver, `otlp/external`, HTTP only, on its own port (4319), with the collector's
  `bearertokenauth` extension. The existing `otlp` receiver stays unauthenticated and cluster-internal, so nothing
  inside the cluster changes.
- **Pipeline.** A fourth pipeline, `metrics/cdevents`: `otlp/external` → `memory_limiter`, a `filter` that keeps only
  `cdevents.*` metrics, `deltatocumulative`, `batch` → `prometheusremotewrite`. An adopter's token can then write
  only CDEvents series, not any metric name.
- **Token.** `store-secrets.sh` generates `monitoring/otel-ingest-token` in each cluster's OpenBao, External Secrets
  syncs it, and the collector reads it from a mounted file. Adopters keep it as a CI secret. Rotating means a new
  value in OpenBao and a collector restart.
- **Ingress.** `otlp.platform.ufawkes.dev` on AKS, path `/v1/metrics` only, TLS from cert-manager, and an
  ingress-nginx rate limit. k3s-lan waits for its local-CA issuer (#2629).
- **Counters per pod.** The collector runs as a DaemonSet, so a deploy reaches whichever pod the Service picks. Each
  pod keeps its own counter, labelled by its `host_name` (resourcedetection, `override: false`). Senders must not set
  `host.name`, and the rules sum over `host_name`. The alternative is a one-replica gateway collector for external
  ingest, which keeps one counter but adds an Application. Recommendation: the DaemonSet first.
- **Sender.** One `curl` per deploy: an OTLP/HTTP JSON body with a monotonic sum, delta temporality, value 1,
  attributes `service`, `environment` and `outcome`.

## Verification Strategy

- Task 1: `tests/unit/test_otel_collector_config.py` checks the metrics pipeline runs `deltatocumulative` before the
  batcher, keeps a series for at least the 30-day DORA window, bounds the streams it tracks, and that collector pods
  label their own counters.
- Tasks 2 and 3: the series moves in k3s-lan's Prometheus after two workflow runs. Then the spike's promtool test runs
  in CI beside the other DORA rule tests.
- Task 4: a request without the token gets 401, a non-`cdevents.*` metric with the token never reaches Prometheus,
  and a deploy event with it does.

## Progress

- 23 Dec 2026: task 1. `deltatocumulative` with `max_stale: 768h`, because at the default 5m every deploy more than
  5 minutes after the last would restart at 1 and `increase()` would stay 0, and `max_streams: 10000`. Negative
  control: `max_stale: 5m` fails the test.
- 23 Dec 2026: task 2. `scripts/send-deploy-event.py` sends one `service.deployed` as an OTLP/HTTP delta and waits
  for `cdevents_service_deployed_total` in Prometheus. It refuses `production` as the environment, so a check never
  counts as a real deploy (`tests/unit/test_send_deploy_event.py`, against a fake collector and Prometheus). The
  manual workflow `cdevents-lan-check.yml` runs it on the `fawkes-lan` runner through port-forwards.
