# Plan: NASA-TLX gauges report the average per task type (#2878, item 1)

`devex_nasa_tlx_overall_workload` and the six dimension gauges are described as averages per task type, but each
submission set them to its own values, so the dashboard showed whoever submitted last. After each submission the
service now averages every stored assessment for that task type and sets the gauges from that.

Still open on #2878: the unauthenticated assessments list identifies developers (security, needs a decision on how
callers authenticate) and the high-workload alert (a Prometheus rule in `platform/`).

## Verification Strategy

- Red: with the averaging scenario's `@known-gap-2878` tag removed, it failed `40.0 == 50.0` (the last submission).
- Green: service suite `32 passed, 2 xfailed` (the two remaining #2878 gaps).
