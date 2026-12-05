# Plan: remove retired DevLake and Jenkins manifests

Traces to #2312 (OC-2, parent #1804 Alpha hygiene). DevLake was decommissioned and
Jenkins replaced by Tekton on 2026-09-16 (ADR-038, ADR-036) and both directories are
already gone from `platform/apps/`, but the YAML that wired them survived: an
`ExternalSecret` for the `jenkins` namespace, a sealed Jenkins credential Backstage
still mounted, a scrape job, a ServiceMonitor, an alert, an example certificate, and
hasura's `devlake` database entry. Dead manifests add cognitive load and can be
re-applied by hand.

Delivered as two stacked PRs to stay inside the 400-line gate (AGENTS.md §2/§10 prefer
small batches; the gate needs a human `large-pr-approved` label to override):

- **#2685** — deletes the manifests and unwires them from the live manifests that
  referenced them. Adds `RETIRED.md`.
- **#2686** — sweeps the remaining references that are not deployable (dashboard
  panels, comments) and adds the enforcing test.

`RETIRED.md` is the record of what was removed and why, so the component names live
there rather than in deployable manifests.

## Verification Strategy

**Red — observed before the change:**

- `grep -riE 'devlake|jenkins' platform/ --include='*.yaml' --include='*.yml'` matched
  19 files, including `externalsecret-jenkins-admin.yaml`,
  `backstage-jenkins-credentials-sealed.yaml` and the `jenkins-metrics` ServiceMonitor.
- `kustomize build` succeeded only because those files still existed.
- After #2685, 7 manifests still named a retired component: the two DORA dashboard
  descriptions, the `platform-components-health-dashboard` ConfigMap and its JSON
  source, `rules/dora.yml`, `golden-path-pipeline.yaml` and the ApplicationSet scope
  comment.

**Green — checked on each branch:**

- `python3 -m pytest tests/unit/test_retired_manifests.py tests/unit/test_devlake_removed.py`
  passes. The new test fails on any `devlake`/`jenkins` occurrence under
  `platform/**/*.yaml|yml`, so the removal cannot regress. It lands in #2686 because it
  would be red against #2685 alone.
- All 29 kustomizations build clean: `for d in $(find platform manifests -name
  kustomization.yaml); do kustomize build "$d"; done`.
- Every changed YAML parses via `yaml.safe_load_all`; both dashboard representations
  parse (YAML load, plus `json.loads` on the embedded dashboard) with the panel titles
  asserted and an abort-before-write guard if any reference survives.
- The dashboard sweep keeps the ConfigMap and its JSON source in step, so regenerating
  the ConfigMap from the source cannot reintroduce the panels.
- `pre-commit run --files <changed>` passes, including kubeconform, the ArgoCD render
  check, YAML/Markdown lint and the conventional-commit check.
- CI green on both PRs: unit tests, Code Quality, Pre-commit, PR Size Gate (305 and
  370 lines, both under 400).

**Not verified here:**

- `argocd app diff` needs a live cluster; the cluster is destroyed nightly per
  `EXECUTION_QUEUE.md`.
- `make k8s-validate` needs `kubeval` (not installed) and a `manifests/` tree this
  checkout does not have. Both are pre-existing gaps unrelated to this change; the
  kustomize builds above cover the same ground.
