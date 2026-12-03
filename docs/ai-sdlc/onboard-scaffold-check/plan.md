# Plan: onboard scaffold-check-fawkes-path to ArgoCD (#2354)

The first service scaffolded from Backstage under the `*-fawkes-path` rule (#2588) gets its
`golden-paths` config, so ArgoCD deploys its gitops repo. The gitops repo
`paruff/scaffold-check-fawkes-path-gitops` was created by hand from `python-fawkes-path-gitops`.
Automating both steps in the template is a separate Beta issue.

## Verification Strategy

- `tests/unit/test_golden_paths_applicationset.py` still passes with the new directory.
- The config's `name` and `repoURL` follow the same shape as the python path (`<name>`, `<name>-gitops`).
- After merge: the ApplicationSet generates an Application for it; a push to the service repo shows a PipelineRun, then an ArgoCD sync.
