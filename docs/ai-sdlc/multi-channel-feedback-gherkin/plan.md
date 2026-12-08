# Plan: multi-channel-feedback stays Gherkin, checking how the channels are wired

KL-19, paruff/fawkes#2712, AT-E3-003. The old feature (10 scenarios) checked a live cluster through
`tests/bdd/step_definitions/feedback_steps.py`. How each channel behaves now has its own feature next to its service
(feedback widget #2869, automation, bot #2874; the CLI has its own pytest suite). What is left for this feature is the
wiring between them, which is in the repository, so it is a config-only feature in `tests/unit/acceptance/` (run by the
unit job).

Passing: the bot, the CLI default, the automation CronJob and the Backstage proxy for the widget's `/feedback/api` all
point at the feedback service's in-cluster address (taken from its Service manifest); the automation runs every 15
minutes and calls `process-validated` with the admin token from its Secret; every metric the feedback analytics
dashboard charts is defined in `services/feedback/app/metrics.py`; both ServiceMonitors select their Service and scrape
its `http` port.

Known gap: `@known-gap-2875`. The bot, the Backstage proxy and the dashboard are deployed, but `feedback-service` is in
`platform/apps-deferred/`, so on a cluster none of the channels works. A human must decide to promote it or defer them.

Not ported: deployment readiness, database cluster, resource limits, non-root and security contexts (cluster state;
limits and security contexts are enforced in the cluster by the Kyverno policies in `platform/policies/`); "BDD tests exist for all channels" and the
end-to-end data flow (the per-channel features cover each hop).

## Verification Strategy

- `4 passed, 1 xfailed`; `--runxfail` fails the gap on its own assertion.
- Red: renaming the bot's target, the CLI default, the Backstage proxy target, the CronJob schedule, a dashboard metric
  and the bot ServiceMonitor port each failed its scenario. All restored.
- The old feature and `feedback_steps.py` are deleted with the final removal (#2714).
