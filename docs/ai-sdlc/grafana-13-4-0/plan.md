# Plan: Grafana image 13.3.2 to 13.4.0

Traces to AC-BETA-06 (no high or critical finding in a deployed image), goal #3054, epic #1805, under the
owner's approval of version bumps (2026-12-15). Scanned with Trivy (HIGH+CRITICAL, linux/amd64):
`grafana/grafana:13.3.2` has 25 findings, `13.4.0` has 9, none critical in either. Only the image tag
changes; the chart (kube-prometheus-stack 93.11.1) and the non-distroless variant stay.

Some findings remain in 13.4.0. They go to the acceptance list under option C if they have no fix.

## Verification Strategy

- `tests/unit/test_grafana_image.py::test_image_is_the_patched_release` now expects 13.4.0. Written red first.
- After Argo CD syncs: Grafana pod Ready, the DORA dashboard renders, Loki/Tempo/Prometheus panels load,
  GitHub sign-in still works (#3052). Any regression: revert this PR.
- `scripts/aks-image-findings.sh` shows Grafana at 9 findings or fewer.
