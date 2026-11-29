# Plan: no public default secrets

From the repository audit of 2026-11-28 (finding 12). Committed secret values
in manifests are tracked in #2437.

## Approach

Without a configured secret, admin endpoints return 503 and the code-review
webhook returns 401. Compare tokens in constant time.

## Verification Strategy

- `pytest` in `services/feedback`, `services/ai-code-review` and
  `services/experimentation` (Python 3.13).
