---
name: promql-rule-audit
description: "Lint and audit PromQL recording and alerting rules for syntax, semantics, label cardinality, alert coverage and DORA compliance"
when_to_use:
- reviewing Prometheus rule files before commit
- auditing existing recording and alerting rules for correctness and cost
- verifying DORA recording rules match live metric names
when_not_to_use:
- designing a multi-window SLO burn-rate alert (use slo-burn-rate-alert)
- checking that DORA metrics show real values end to end (use dora-metrics-validate)
inputs:
  rule_files:
    type: list[path]
    description: Prometheus rule or rule-test files to audit
  live:
    type: boolean
    description: also query the live Prometheus for metric existence and cardinality
outputs:
  audit:
    type: markdown
    description: errors, warnings, DORA compliance and optimizations with line numbers
  fixes:
    type: yaml
    description: suggested patches for the rule files
escalation: If promtool check rules fails, report its errors first and stop before the semantic checks; without Prometheus access, skip the live checks and say so
---

# Skill: promql-rule-audit

## Purpose

Lint, validate, and audit PromQL recording and alerting rules. Checks syntax, semantics, label cardinality, alert coverage, and DORA metric compliance.

## When to Use

- Reviewing Prometheus rule files before commit
- Auditing existing rules for correctness and performance
- Verifying DORA recording rules match live metric names
- Generating new rules from templates

## Capabilities

1. **Syntax Validation** — `promtool check rules`, PromQL parser
2. **Semantic Analysis** — Label cardinality, metric existence, vector matching
3. **Best Practice Checks** — `for` clauses, severity labels, annotation templates
4. **DORA Compliance** — Verify `dora:*` rules match live metric names (argocd_app_sync_total, tekton_pipelines_controller_pipelinerun_duration_seconds_bucket, ALERTS_FOR_STATE)
5. **Alert Coverage** — Ensure critical paths have alerts, no alert fatigue
6. **Recording Rule Efficiency** — Detect expensive queries, missing `increase()` vs `rate()`

## MCP Tools Used

- `prometheus-mcp`: `prom_query`, `prom_metadata`, `prom_discover`
- `promtool` (local): `check rules`, `test rules`

## Prompt Template

```
You are a PromQL rule auditor. Analyze the provided rule file(s) for:

### Syntax & Semantics
- [ ] `promtool check rules` passes
- [ ] All metric names exist in Prometheus (query `prom_discover`)
- [ ] Label cardinality < 100k (check `count_values` on high-cardinality labels)
- [ ] Vector matching: `on()` / `ignoring()` used correctly
- [ ] `increase()` vs `rate()` used appropriately for counters
- [ ] Histogram rules use `histogram_quantile` correctly

### Alerting Rules
- [ ] Every alert has `for:` clause (>= 1m for non-critical)
- [ ] Severity label: critical | warning | info
- [ ] Summary annotation with template
- [ ] Runbook annotation or link
- [ ] No alerts on `_total` counters without `increase()`

### Recording Rules
- [ ] Naming convention: `level:metric:operation_window` (e.g., `dora:lead_time_hours:p50_30d`)
- [ ] Interval set appropriately (30s for high-freq, 1m+ for expensive)
- [ ] No redundant rules (same expr, different name)
- [ ] Window sizes match retention (30d window needs 35d+ retention)

### DORA-Specific (platform/apps/prometheus/rules/dora.yml)
- [ ] `dora:argocd_syncs:increase30d` uses real `argocd_app_sync_total` metric
- [ ] `dora:lead_time_hours:p50_30d` uses `tekton_pipelines_controller_pipelinerun_duration_seconds_bucket`
- [ ] `dora:outage_age_hours:current` reads `ALERTS_FOR_STATE{alertname="ArgoCDAppDegraded"}`
- [ ] `dora:rework_rate:ratio` uses `argocd_app_sync_total` correctly
- [ ] Per-app rules (`*_by_app`) use `label_replace` correctly

### Anti-patterns
- [ ] No `offset` in recording rules (use in tests only)
- [ ] No `absent()` without `or vector(0)`
- [ ] No division without `> 0` guard
- [ ] No `sum()` without `by()` when labels needed
```

## Process

1. Run `promtool check rules` on each file; stop on syntax errors.
2. Work through the "Prompt Template" checklist, querying Prometheus as the numbered "Workflow" says.
3. Report in the "Output Format" with line numbers and suggested fixes.

## Workflow

1. Read rule file(s)
2. Run `promtool check rules`
3. Query Prometheus for metric existence (`prom_metadata`)
4. Check label cardinality for high-cardinality labels
5. Validate DORA rules against live metric names
6. Report findings with line numbers and suggested fixes

## Output Format

```
## PromQL Rule Audit: <file>

### ERRORS (promtool fails)
- Line X: ...

### WARNINGS (semantic issues)
- Line X: High cardinality label 'pod' (est. 50k values)
- Line Y: Missing 'for:' clause on alert

### DORA COMPLIANCE
- [ ] dora:deployment_frequency:rate30d matches live metric
- [ ] dora:lead_time_hours:p50_30d uses correct histogram

### OPTIMIZATIONS
- Rule X: Consider increasing interval from 30s to 1m
- Rule Y: Add `by (job)` to preserve label

### SUGGESTED FIXES
```yaml
# patch for <file>
```
```

## Example Usage
```
/promql-rule-audit platform/apps/prometheus/rules/dora.yml
/promql-rule-audit --live --dora  # queries live Prometheus
/promql-rule-audit tests/prometheus/dora_rules_test.yml  # validates test file
```
