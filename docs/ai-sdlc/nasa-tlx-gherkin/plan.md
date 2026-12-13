# Plan: NASA-TLX stays Gherkin, with real steps that run in CI

KL-19, paruff/fawkes#2713. The old feature (14 scenarios) described a deployed service and several integrations;
`nasa_tlx_steps.py` never ran against it (`devex-survey-automation` is in `platform/apps-deferred/`). The feature moves
next to the service (`services/devex-survey-automation/tests/acceptance/`) and runs in `service-python-tests.yml`.

The service uses async SQLAlchemy on asyncpg, so, like the feedback slice (#2869), it runs against a throwaway
PostgreSQL from `testcontainers`.

Passing (5 scenarios, 7 tests): the form has a 0-100 slider for each of the six dimensions and optional duration and
comment; a submission is stored with its overall workload (performance inverted: 27.5 for the old example) and counted;
out-of-range ratings are refused; workload is reported per task type; every metric on the NASA-TLX Grafana dashboard is
exported.

Known gaps, `@known-gap-2878`, strict xfails: the per-task gauges hold the last submission, not the average; the
unauthenticated assessments list identifies each developer; no alert fires on high workload.

Dropped, listed in #2878 as described but not built: the Tekton prompt, a `/nasa-tlx` Mattermost command, a Backstage
link, opt-out, retention and export, a report, before/after comparison. The seven-task-type outline added nothing the
per-task-type scenario does not check.

## Verification Strategy

- `7 passed, 3 xfailed`; service suite `31 passed, 3 xfailed`; `--runxfail` fails each gap on its own assertion.
- Red: not inverting performance, a 0-10 frustration slider, allowing 200 for mental demand, `MAX` for the task-type
  average and renaming a dashboard metric each failed its scenario; a temporary alert rule (`> 70` on the workload
  gauge) turned the alert gap into a strict XPASS failure. All restored.
