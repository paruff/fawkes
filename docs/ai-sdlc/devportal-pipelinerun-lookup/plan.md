# Plan: the devportal check finds the run and the catalog entry the way the platform names them

Traces to #2354 (Beta B2, epic #1805). The check
`PipelineRun for beta-check-fawkes-path in fawkes` failed although a completed run for that repo
exists: the scaffolded trigger names every run `scaffolded-fawkes-path-<id>`, and the script looked
for the service name in the run's name. The catalog check also failed: the scaffolded repo's
`catalog-info.yaml` names the component `beta-check`, not the repo name. The check now reads the name
from the repo's `catalog-info.yaml` (falling back to the repo name, with a warning).

## Verification Strategy

- `tests/unit/test_devportal_pipelinerun_lookup.py` runs the script against stub `kubectl`, `gh` and
  `curl`: a run named `scaffolded-fawkes-path-x` whose `app-repo` param matches the repo passes
  (red before the change); a run for another repo, or for a repo whose name only starts the same,
  does not. A fourth test pins that the catalog lookup uses the name in `catalog-info.yaml`.
  Written red first.
- Against `fawkes-dev-aks`, read-only: `scripts/validate-golden-path-devportal.sh --repo
  paruff/beta-check-fawkes-path` passes all four checks (run 2026-12-15: repo, catalog-info, component `beta-check`, run
  `scaffolded-fawkes-path-2qqxj`).
