# Plan: uFawkesPipe v3.0.0

Follows #2397 (CI plan) and its item 5.

## Approach

Pin every uFawkesPipe call and the hook `rev` to v3.0.0. Set
`fail-on-critical: false` on the templates' vulnerability scans, which are
report-only: v3.0.0 applies that input to the filesystem scan. Keep the DORA
wrapper jobs; the guard's own logging (uFawkesPipe#329) is not in v3.0.0.

## Verification Strategy

- `pytest tests/unit/test_ufawkespipe_pins.py`.
- `pre-commit run --all-files` with the new hooks.
- The PR's own Main CI Gate and security scan run on the new pin.
