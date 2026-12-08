# Plan: product-analytics stays Gherkin, with real steps that run in CI

KL-19, paruff/fawkes#2711. The feature (20 scenarios) had no step definitions. Plausible is deferred and not a Fawkes
service, so these are configuration claims: the kept Gherkin lives in `tests/unit/acceptance/` and runs in the unit CI
job (pytest-bdd is in the root `requirements-dev.txt`). A `@known-gap-<issue>` tag makes a scenario a strict xfail
(`tests/unit/acceptance/conftest.py`).

Change: rewritten to what Fawkes configures (4 scenarios): sign-up disabled and logins required, failed logins not
logged; Backstage reports as `backstage.fawkes.idp` with the script from Plausible's own base URL and proxies
`/plausible/api` to the Plausible Service and port; accounts in the shared Postgres `plausible_db` with the stored
login, events in the bundled ClickHouse Service.

Found, not fixed: `plausible-secret` commits placeholder admin and secret-key values (`@known-gap-2860`,
paruff/fawkes#2860).

Not ported: Plausible's own product features (dashboards, real-time view, top pages, sources, devices, browsers, script
size, retention options); they belong to the third-party product, not Fawkes. Event delivery needs a running Plausible.

## Verification Strategy

- 3 pass, 1 xfail. Red: registration enabled, a different Backstage domain, the proxy on another port, and another
  ClickHouse host each failed the matching scenario; restored.
