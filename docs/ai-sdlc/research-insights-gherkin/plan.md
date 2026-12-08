# Plan: research-insights-dashboard stays Gherkin, with real steps that run in CI

KL-19, paruff/fawkes#2711 (first of five). Maintainer decision: product and UX features stay Gherkin; every step
asserts something real and runs in CI. The feature (13 scenarios) had no step definitions, so it never ran.

Where: `services/insights/tests/acceptance/`, so `service-python-tests.yml` runs it in the service's own pinned
environment (with pytest-bdd from the root `requirements-dev.txt`) and editing it triggers CI; no workflow change.
`tests/acceptance/README.md` indexes kept features for stakeholders.

Change: rewritten in business language (6 scenarios): overview totals and 7/30-day windows, counts by status,
validation rate and time to action per category, the most used tag, and dashboard sections reading only numbers the
service publishes. Steps record insights via the service's models in SQLite, run the real exporter, read the registry.
`validate-at-e3-001.sh` points at the new path; the feature is tagged `@AT-E3-001`. Not ported: chart types, colours,
interpolation, dropdowns (Grafana rendering).

## Verification Strategy

- 6 scenarios pass; service suite 39 pass. Red: a 1-day "7-day" window, drafts counted as validated, time to action in
  minutes, a renamed dashboard row each failed the matching scenario; restored.
