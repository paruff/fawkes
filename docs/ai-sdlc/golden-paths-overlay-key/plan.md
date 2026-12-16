# Plan: golden-paths ApplicationSet, rename the environment `path` key to `overlay`

Traces to AC-BETA-01 and 04 (B3, goal #3053) (production environment), epic #1805. The owner approved the fix on 2026-12-16.

The bootstrap apply of #3053 created the six staging and prod Applications, and all six stayed `Unknown` with
"app path does not exist". The matrix generator merges the git generator's `path` object over the list element's
`path: overlays/beta`, so `source.path` became a stringified map. The fix renames the list key to `overlay`. One
manifest and its test change; the Applications regenerate on the next hand apply of this file (bootstrap does not
self-heal, KL-14).

## Verification Strategy

- `tests/unit/test_golden_paths_environments.py` went red first (four tests: the key was still `path`, and the new
  `test_environment_keys_do_not_shadow_the_git_generator` named it) and is green with `overlay`.
- `kubectl diff -f platform/bootstrap/golden-paths-applicationset.yaml` shows only the key rename and the template
  line.
- After the apply: every `<svc>-staging` and `<svc>-prod` Application leaves `Unknown`, the `staging` and `prod`
  namespaces exist with the `restricted` Pod Security label, and `kubectl get events -n staging` shows no admission
  errors.
