# Plan: Change Failure Rate is tested on the real rule, not a copy

KL-19. `dora-change-failure-rate-calculation.feature` (4 scenarios) tested a four-line `calculate_change_failure_rate`
function defined inside its own step file. It exercised that copy, not the product: the metric the platform serves is
the PromQL recording rule `dora:change_failure_rate:ratio30d` in `platform/apps/prometheus/rules/dora.yml`.

The right tool is `promtool test rules`, which `tests/prometheus/dora_rules_test.yml` already uses (also a pre-commit
hook). It covered 0%, 25% and no data. The feature's other known inputs are added there: 2 failed of 20 syncs is 10%,
and every sync failing is 100%. The feature and its step file are removed.

## Verification Strategy

- `promtool test rules tests/prometheus/dora_rules_test.yml` (Prometheus 3.5.4 image) passes with the new case.
- Mutating the rule to count Succeeded instead of Failed made it fail; restored.
