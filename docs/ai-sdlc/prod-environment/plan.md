# Plan: a staging and a prod Application per golden-path service

Traces to #3053 (Beta B3, epic #1805) and the design in `design.md`, with the owner's decisions of 2026-12-15:
shared `staging` and `prod` namespaces, staging on `overlays/beta`, and one AppProject per environment
(approved, including the RBAC change).

This PR is step 3's repo-side half: the ApplicationSet, the two AppProjects and the RBAC lines. It must merge
**after** the `-gitops` overlays set their namespaces to `staging` and `prod` (otherwise the new Applications
sync into namespaces the overlays do not use), and the owner removes the old `<svc>` Applications by hand
afterwards (`applicationsSync: create-update` never deletes them). The old `golden-paths` project stays until then.

## Verification Strategy

- `tests/unit/test_golden_paths_environments.py` (8 tests, red first): the matrix has `staging` and `prod`;
  paths and namespaces are as decided; Applications are named `<svc>-<env>` in project `golden-paths-<env>`;
  the namespace is created and labelled by the Application (four required labels plus Pod Security `restricted`);
  each AppProject is limited to its own namespace; both are in the bootstrap kustomization.
- `tests/unit/test_azure_argocd_root.py::test_developers_sync_staging_only_and_approvers_sync_production`:
  developers sync `golden-paths-staging/*` only; approvers sync `golden-paths-prod/*`.
- `kubectl kustomize platform/bootstrap` renders (checked: four AppProjects, three ApplicationSets).
- `terraform plan` of `infra/azure-argocd` shows one change, the `policy.csv` lines.
- After merge and apply, on `fawkes-dev-aks`: `kubectl get app -n argocd` shows `<svc>-staging` and `<svc>-prod`
  Synced and Healthy for Python and Java, in namespaces `staging` and `prod`.
