# Plan: parse containerd (CRI) logs in the OTel collector

Issue: [#2770](https://github.com/paruff/fawkes/issues/2770). Found on the k3s-lan lab: the `filelog` receiver in
`platform/apps/opentelemetry/otel-collector-application.yaml` parsed Docker's JSON wrapper, but containerd writes
`<time> <stdout|stderr> <F|P> <message>`. Every line failed with `move: field does not exist: attributes.log`, so
log attributes were lost. A `cri_parser` regex now replaces the JSON wrapper parser. Partial lines (tag `P`) are not
recombined.

## Verification Strategy

- `tests/unit/test_otel_filelog_cri.py` (red on the old config, green now): no JSON-wrapper parser, and the CRI regex
  splits a containerd line.
- Ran `otel/opentelemetry-collector-contrib:0.114.0` (the pinned image) on sample CRI files: no operator errors,
  timestamps parsed for `Z` and `+00:00`, `pod_name`, `namespace`, `container_name` and `stream` set, `trace_id` extracted.
- After sync on a cluster: no `failed to process token` errors in the collector log.
