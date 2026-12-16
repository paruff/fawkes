# Plan: golden-paths AppProjects may create their own Namespace

Traces to AC-BETA-01 and 04 (B3, goal #3053) (production environment), epic #1805. The owner approved this AppProject change on
2026-12-16.

After the ApplicationSet fix (#3160) the six staging and prod Applications resolve their path, but the sync fails
with `resource :Namespace is not permitted in project golden-paths-staging`. The Applications use
`CreateNamespace=true` and `managedNamespaceMetadata`, which apply a cluster-scoped Namespace, and the two AppProjects
whitelist only namespaced resources. The fix adds `clusterResourceWhitelist` with `Namespace` and nothing else to both
projects. Each project's `destinations` still limit it to its own namespace (`staging` or `prod`). This is an RBAC
change: it needs a human reviewer, and the files are applied by hand after merge (bootstrap does not self-heal, KL-14).

## Verification Strategy

- `tests/unit/test_golden_paths_environments.py::test_each_project_may_create_only_a_namespace_at_cluster_scope`
  went red first (no whitelist) and is green with exactly `[{group: "", kind: Namespace}]` in both projects.
- `kubectl diff -f` for each project file shows only the added whitelist.
- After the apply: the `staging` and `prod` namespaces exist with the `restricted` Pod Security label, every
  `<svc>-staging` and `<svc>-prod` Application leaves `OutOfSync/Missing`, and `kubectl get events -n staging` shows
  no admission errors.
