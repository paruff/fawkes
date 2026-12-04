# Plan: platform-e2e scenario follows the Tekton delivery path

Traces to paruff/fawkes#2631 and #2636. The full-platform scenario still walked
Jenkins, SonarQube and Harbor, and checked the Jenkins pod with a label selector
that succeeds even when nothing matches. It now walks the real path: Tekton
EventListener, the golden-path Pipeline with its four gates, and a Succeeded
PipelineRun, using named lookups that fail when the object is missing.

## Verification Strategy

- Red (observed): "Jenkins pipeline configuration missing", "jenkins not running",
  2/4 automation checks.
- Green (observed): the synthetic scenario, 4/4 automation checks, 5/5 component
  health and platform readiness all pass on `fawkes-dev-aks`.
- The plane results the scenario aggregates (cluster, gitops, portal, devsecops,
  observability, registry) are unchanged and still decide the final status, so
  `make validate-plane-platform-e2e` is green only when each plane is.
- `shellcheck`, `shfmt` via pre-commit.
