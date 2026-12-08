# Plan: Change Failure Rate from incidents (#1805, criterion 4)

## Context

`dora:change_failure_rate:ratio30d` counts failed Argo CD syncs. #1805 asks for Change Failure
Rate computed by matching real incidents to deployments. The incident signal already exists:
the `ArgoCDAppDegraded` alert, which MTTR reads (ADR-038 keeps DORA in PromQL rules).

## Approach

New rules in `platform/apps/prometheus/rules/dora.yml` and its live copy in
`prometheus-application.yaml`, next to the failed-sync rate rather than replacing it:

- `dora:change_incident:by_app`: 1 while an `ArgoCDAppDegraded` incident is in its first 10
  minutes and the app had a successful sync in the 70 minutes before; 0 otherwise. An incident
  is an alert at least 60s old (`for: 1m`, so it fired), read from `ALERTS_FOR_STATE`.
- `dora:change_incidents:increase30d_by_app`: how often that turned on in 30 days.
- `dora:change_failure_rate:incident_ratio30d` and `..._by_app`: change-caused incidents over
  successful syncs.

Limits: a deploy in the first 10 minutes of an incident it did not cause is counted as its
cause, and incident counting starts when the rules deploy (no backfill). A dashboard panel
follows in its own PR.

## Verification Strategy

- `tests/prometheus/dora_cfr_incidents_test.yml` (1m evaluation; the existing file evaluates
  hourly) failed before the rules existed and passes after: deploy then incident is 1, an
  incident three hours later is 0, a fix deployed mid-incident gives 0.5, and a sub-minute
  blip is 0. `dora_rules_test.yml` still passes, and `promtool check rules` passes.
- `tests/unit/test_dora_rules_and_dashboards.py` passes: the reference and live copies match.
- Evaluated against live `fawkes-dev-aks` Prometheus at the 2026-12-08 22:50:34Z incident
  (the canary rollback proof): `python-fawkes-path` reads 1 two minutes in (0 while the alert
  was pending), and every other app reads 0.
- After sync: `dora:change_failure_rate:incident_ratio30d` returns a series.

## Dashboard (follow-up PR)

The "Change Failure Rate (%)" stat panel shows both rates, failed syncs and incidents after
deploys, and the per-service panel plots both per app. Verified by
`test_change_failure_rate_panel_shows_the_rate_from_incidents` and the per-app rule test, both
failing before the panel change.
