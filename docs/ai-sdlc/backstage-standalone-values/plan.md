# Plan: delete the divergent Backstage values.yaml

Item 3 of #2726; follows the nesting fix (docs/ai-sdlc/backstage-values-fix/plan.md). `platform/apps/backstage/values.yaml`
disagreed with the values Argo CD uses and nothing read it. Deleted; the README and TECHDOCS_README now point at the
Application, and the strict `xfail` test that pinned the divergence is removed.

## Verification Strategy

- Static: `pytest tests/unit/test_backstage_values.py` passes with the standalone-values test and marker removed.
- `grep -rn "backstage/values.yaml"` finds no live reference outside archived docs.
