# Plan: feedback-widget stays Gherkin, with real steps that run in CI

KL-19, paruff/fawkes#2712. The old feature (17 scenarios) ran against a live cluster through
`tests/bdd/step_definitions/feedback_steps.py`; `feedback-service` is in `platform/apps-deferred/`, so in practice it
never ran. Like #2856, #2858 and #2868, it moves next to its service (`services/feedback/tests/acceptance/`) and runs in
`service-python-tests.yml`.

The service's SQL is PostgreSQL-only (asyncpg, `BYTEA`, `DO $$`), so SQLite cannot stand in. The scenarios run the
real service against a throwaway PostgreSQL started by `testcontainers` (pinned in `requirements-dev.txt`; GitHub
runners and colima both have Docker, so the workflow is unchanged), with GitHub faked at its HTTP API.

Ten scenarios, all passing: health with the database connected; a submission is stored as open with a positive sentiment
and counted in `feedback_submissions_total`; a rating of 6 is refused; feedback types (two accepted, an unknown one
refused); a screenshot with browser and user agent, retrieved unchanged by an admin; listing needs an admin token (401
without, 403 wrong); an admin resolves feedback and the statistics follow; a bug report opens a labelled GitHub issue and
links it.

Not ported, and why: deployment, database cluster, ingress host, resource limits and non-root (deferred app, no cluster;
they become `tests/smoke/` checks when it is promoted); the Backstage proxy target (not in the repo's Backstage config).
The service's existing unit tests stay as they are.

## Verification Strategy

- `10 passed`; the whole service suite `80 passed`.
- Red: in `app/main.py` accepting a "rant" type, `MAX` for the average rating, inverting `has_screenshot`, not counting
  submissions, 403 for a missing token, and in `app/github_integration.py` labelling bugs "defect": 6 scenarios failed,
  each on its own assertion. All restored.
- The old `tests/bdd` feature and `feedback_steps.py` (shared with multi-channel-feedback) are deleted with the final
  removal (#2714).
