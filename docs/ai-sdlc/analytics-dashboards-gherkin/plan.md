# Plan: analytics-dashboards stays Gherkin, with real steps that run in CI

KL-19, paruff/fawkes#2711. The feature (27 scenarios) had no step definitions and the service had no tests at all.
Like the research-insights feature (#2856), it moves next to its service
(`services/analytics-dashboard/tests/acceptance/`) and runs in `service-python-tests.yml`.

The service turned out to be mostly hard-coded: it returns invented "development" numbers whenever Plausible or the
experimentation service is unreachable, adoption, segments and funnels are constants, and it cannot read the
experimentation service's real response. So the feature is rewritten to state the behaviour wanted (5 scenarios), with
the real service and its upstreams faked at their HTTP APIs (`httpx.MockTransport`):

- passes now: health; usage trends are Plausible's numbers (users, page views, bounce rate, session length, top page)
  and are exported for Prometheus.
- `@known-gap-2857`, run as strict xfails via a `pytest_bdd_apply_tag` hook (paruff/fawkes#2857): an outage is reported,
  not hidden; experiment results come from the experimentation service's real response; feature adoption reflects
  recorded usage. Run with `--runxfail`, each fails on its own assertion (200 with invented numbers, 500, 5 constant
  features).

Not ported: the scenarios that described the constants themselves (segment names and engagement scores, funnel steps,
85% conversion); asserting hard-coded values would test nothing. Real-time refresh and replicas need a deployment.

## Verification Strategy

- 2 pass, 3 xfail. Red: forcing the bounce rate to 0 and exporting 0 users each failed the usage scenario; restored.
