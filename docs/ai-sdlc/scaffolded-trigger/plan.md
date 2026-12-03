# Plan: scaffolded services get a PipelineRun (#2354)

A push to main of any `paruff/<name>-fawkes-path` repo starts the shared pipeline. Image,
gitops repo and app repo are derived from the pushed repo's name; the two fixed repos keep
their own triggers and are excluded so a push never builds twice. `<name>-fawkes-path-gitops`
never matches. The admission policy accepts the derived values only when they agree with `app-repo`.

Owner decision: naming rule `*-fawkes-path` (2026-12-03). Not done here: creating the
`-gitops` repo and the `platform/apps/golden-paths/<name>/config.yaml` per service.

## Verification Strategy

- `tests/unit/test_eventlistener_naming_rule.py` (red before, green after): filter regex, HMAC kept, exclusions, template derives all values, policy ties params to `app-repo`.
- Existing listener tests updated for three triggers and templates.
- `kubectl apply --dry-run=server` against fawkes-dev-aks compiles the CEL policy.
- After merge: push to a `*-fawkes-path` repo and see a PipelineRun.
