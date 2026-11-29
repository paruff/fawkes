# Plan: uFawkesPipe v3.1.0

Follows #2473 and #2475, which pinned one workflow to an unreleased commit that
v3.1.0 now contains.

## Verification Strategy

- `pytest tests/unit/test_ufawkespipe_pins.py` (red on `main` before this).
- The PR's Main CI Gate, security scan, dependency review and manifest checks
  run on the new pin.
