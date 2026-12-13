# Plan: the AI observability dashboard's service breakdown and timeline work (#2841)

- **Alert groups by service:** `smart_alerting_grouped_total` gets a `service` label, taken from each group's grouping
  key (`service:alertname:severity`), so the "Alert Groups by Service" pie can split by service.
- **Timeline UI:** `ui/timeline.html` is copied into the anomaly-detection image and served at `/timeline`; it calls the
  API on the same origin instead of a hard-coded `anomaly-detection.fawkes.local`.

Found while testing the counter, and fixed because the label change can't work without it: `process_alerts` never
completed. The correlator stored alerts converted with `.dict()` (datetimes are not JSON-serialisable for Redis), and
`process_alerts` then used attribute access on the dict groups. Both raised inside a `try` that only logs, so no alert
was ever suppressed, routed or counted.

## Verification Strategy

- Red: new `test_process_alerts.py` failed (the logged error was `Object of type datetime is not JSON serializable`);
  the new `/timeline` test returned 404; the image check failed.
- Green: smart-alerting `72 passed`, anomaly-detection `71 passed, 3 xfailed` (pre-existing), dashboard checks `12 passed`
  with both #2841 xfails removed.
- Red after: reverting the dict access, or labelling every group with a fixed service, each failed a test.
