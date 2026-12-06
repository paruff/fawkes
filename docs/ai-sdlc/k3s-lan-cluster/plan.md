# Plan: k3s-lan as a usable dev-test cluster

Issue: [#2770](https://github.com/paruff/fawkes/issues/2770). Decision: [ADR-041](../../adr/ADR-041-lan-k3s-cluster.md).

## Fix: ingress-nginx never Ready on the lab VM

containerd's default AppArmor profile denies nginx's reload signal on the Ubuntu 26.04 Lima VM
(`apparmor=DENIED operation=signal signal=hup`), so the controller never turns Ready, the admission webhook has no
endpoints and Argo CD cannot diff `tekton`, `prometheus-stack` or `python-fawkes-path`. The lab copy
(`platform/lab/ingress-nginx-application.yaml`, the one the `lab-platform` ApplicationSet follows) sets
`appArmorProfile: Unconfined` on the controller container. The AKS copy in `platform/apps/` is untouched.

## Verification Strategy

- `helm template` of chart 4.15.1 with the values before and after differs only by the added `appArmorProfile`.
- After sync: both controller pods Ready, all Argo CD Applications Synced and Healthy, `make test-live-lan` passes.

## OTel collector in the lab

`platform/lab/otel-collector-application.yaml` is the real collector Application with logs and traces sent to the
`debug` exporter, because Loki and Tempo are not in the lab. Metrics still go to the lab Prometheus
(`prometheus-prometheus.monitoring`, remote-write receiver on). It is listed in `lab-platform`. The collector runs as a
DaemonSet, so it lands on the control-plane node only; the workers carry the `fawkes.io/intermittent` taint.

## Verification Strategy (OTel collector)

- `tests/unit/test_lab_cluster.py`: the lab copy differs from the real one only in the logs and traces exporters.
- After sync: Application `otel-collector` Synced and Healthy, collector pod Ready, no exporter errors in its log,
  OTel metrics visible in Prometheus; `make test-live-lan` still passes.

## Fix: collector parses containerd (CRI) logs

Same change as the `main` fix (see `docs/ai-sdlc/otel-filelog-cri/plan.md` there), applied to the lab copy and the
branch's copy of the real file so `test_lab_otel_collector_differs_only_where_the_lab_needs_it` keeps holding.

## Verification Strategy (CRI parser)

- `tests/unit/test_otel_filelog_cri.py` and `tests/unit/test_lab_cluster.py` pass.
- After re-applying the lab ApplicationSets and a sync: no `failed to process token` errors in the collector log.

## Fix: container names with hyphens in the collector's filelog

Same change as the `main` fix (path regex `[^-]+` → `.+` for the container name), on the lab copy and the branch's
copy of the real file. Verification: `tests/unit/test_otel_filelog_cri.py` and `tests/unit/test_lab_cluster.py`; after sync, no
`regex pattern does not match` errors in the lab collector log.
