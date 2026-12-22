# Plan: right-size CPU and memory requests from measured use

Traces to #3508: the dev cluster requests 9.98 cores and uses 0.74 (one snapshot, 2026-12-22). A snapshot hides
peaks, so no request changes until 7 days of data are committed and a person approves them.

Order: the evidence tool, the 7-day table beside this plan, then approved changes in small PRs, largest gap first.
The node count is #3495.

## Measuring

`python3 scripts/resource-evidence.py --url http://localhost:9090 --days 7 > evidence.md`, through a port-forward to
`prometheus-prometheus`. The queries are heavy for its 2Gi limit: run one copy while Grafana is idle. 7 days did not complete on 2026-12-22; `evidence.md` is a 3-day first pass
to redo over 7 days before any request changes.

## Verification Strategy

- `tests/unit/test_resource_evidence.py` runs the script against a fake Prometheus: one row per workload, suggestions
  never below the observed max, totals count every pod, a 503 is retried, a timed-out throttle read shows `n/a`.
- Each request-change PR: no rise in CPU throttling or OOM kills for a week, and a green `golden-path-verification`
  run linked on #3508.

## Applied

- `db-shared-dev` CPU request 250m to 100m (observed max 28m); memory is a separate review.
- Backstage (2 pods) and Grafana CPU requests 150m to 50m (observed max 25m and 15m); memory is a separate review.
