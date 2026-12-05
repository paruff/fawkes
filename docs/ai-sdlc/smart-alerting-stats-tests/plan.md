# Plan: retire the smart-alerting BDD feature

KL-19. `smart-alerting.feature` (8 scenarios) never ran in CI. Seven of its behaviours are now covered where the
code lives: grouping, dedup and priority by `test_correlation.py`; flapping and cascade suppression by
`test_suppression.py` (#2670); severity routing, owner lookup and runbook enrichment by `test_routing.py` (#2669).

The two statistics scenarios were hollow: the step recomputed `suppressed / received` inside the test and hard-coded a
5% "false alert rate" (the service tracks none), so they proved nothing about the service. `test_stats.py` now calls
the real `/api/v1/stats` and `/api/v1/stats/reduction` handlers: counts, rounding, zero traffic, the inclusive 50%
target and the Redis-down 503.

Not covered, and never was: a false-alert rate (not implemented), and "similar past incidents" / "recent changes" are
placeholder strings in `_enrich_context`, so asserting them would assert a stub.

## Verification Strategy

- 70 service tests pass (5 new). Mutating the target comparison (`>=` to `>`) and the rounding made them fail; restored.
