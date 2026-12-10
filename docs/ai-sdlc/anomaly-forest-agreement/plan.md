# Plan: a forest hit needs a second opinion (#2716)

`_detect_isolation_forest` uses `contamination=0.05` and min-max scaled scores, so on any series of
20 or more samples the top point scores 1.0 and is reported — a flat series came back `critical`
with confidence 0.33.

`detect_anomalies` now keeps an Isolation Forest hit only when a statistical method flagged the same
timestamp: it collects the timestamps the z-score, IQR and rate-of-change methods returned, then
filters the forest's hits against that set. `_detect_isolation_forest` is untouched (its own unit
test calls it directly), and `contamination` and `ANOMALY_THRESHOLD` are unchanged. The strict
`xfail` on `test_a_quiet_metric_produces_no_anomaly` is gone.

## Verification Strategy

```bash
cd services/anomaly-detection && uv run --no-project --python 3.13 \
  --with-requirements requirements.txt --with-requirements requirements-dev.txt \
  python -m pytest -q tests
```

- Red first: marker removed, code untouched → `1 failed, 71 passed, 2 xfailed`, the failure being
  `test_a_quiet_metric_produces_no_anomaly`.
- After the change: `72 passed, 2 xfailed`.
- The spike tests in the same file still pass, so real spikes keep their severity — the stop rule
  did not fire.
