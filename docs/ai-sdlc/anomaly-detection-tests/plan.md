# Plan: anomaly-detection tests replace the BDD feature

KL-19. `anomaly-detection.feature` (12 scenarios) ran through steps that only asserted a string appeared in a source
file (`'@app.get("/health")' in main.py`, `"Isolation Forest" in detector.py`). Nothing detected an anomaly.

Change (the existing `test_detector.py` and `test_main.py` are kept untouched): `tests/unit/test_detection_algorithms.py` runs each algorithm on synthetic series (spike found at the right point, steady
and constant series quiet, too-few samples ignored), and `detect_anomalies` end to end against a fake Prometheus
(error-rate and CPU spikes, severity bands, confidence from agreeing methods, unusable answers). `test_app.py` covers
the anomalies API and filters, stats, RCA trigger, the Alertmanager payload and the rule-based RCA and runbooks.

Found, not fixed (tests only here; each is pinned with a strict `xfail` so the fix turns it green):
1. `from .models import detector` in `app/main.py` and `app/detector.py` points at `app/models`, which does not
   exist (the Dockerfile copies `models/` beside `app/`). In the image, models never initialise, `/ready` is always
   503, `/api/v1/models` is a 500 and the continuous detection loop dies on start. The service is not deployed, so
   nothing noticed. The old scenarios could not: they grepped the source.
2. Isolation Forest (contamination 0.05, min-max scaled) always flags its top point on any series of 20+ samples, so a
   steady metric is reported `critical` (confidence 0.33). This is the false-positive problem the old "false
   positive rate under 5%" scenario claimed to check, and the "false positive rate" is a low-confidence share.
3. An unrecognised metric gets one cause and one remediation although the comment says "at least 3".

Not covered: the correlated-metrics lookup and the LLM suggestion path (need Prometheus/LLM fakes; follow-up), and
"detected within 5 minutes" (a timing claim for `make test-live` once deployed).

## Verification Strategy

- 70 pass (incl. the pre-existing tests), 3 xfail (items 1 and 2). Mutations failed tests, then restored: severity band, z-score threshold, alert
  severity label, deployment-first ordering.
