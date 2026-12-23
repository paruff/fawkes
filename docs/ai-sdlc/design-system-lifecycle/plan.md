# Plan: stop calling placeholder components production-ready

**Traces to:** fawkes#2847

41 of the 42 components in `design-system/src/components/` render a bare `div`. Only `Button` is
real. The Backstage catalog still lists the design system, its components API and its Storybook as
`lifecycle: production`, and the README advertises "30+ Production-Ready Components".

## Changes

1. `design-system/catalog-info.yaml`: the three entities move from `production` to `experimental`.
2. `design-system/README.md`: the feature line says that `Button` is built and the rest are
   placeholders.
3. `tests/unit/test_design_system_lifecycle.py` keeps both claims honest until the components exist.

Building the components is separate work and needs a priority order from the owner.

## Verification Strategy

| Criterion                                   | Evidence                                              | How                                                                      |
| ------------------------------------------- | ----------------------------------------------------- | ------------------------------------------------------------------------ |
| No entity claims production                 | `grep -c 'lifecycle: production'` prints 0            | The issue's VERIFY command; `test_no_design_system_entity_claims_production` |
| The README makes no production-ready claim  | The phrase is gone from `design-system/README.md`     | `test_readme_does_not_claim_production_ready_components`                 |
| Nothing depended on `production`            | No other catalog entity or test reads the lifecycle   | `git grep` for the lifecycle and the entity names                        |
| The test failed before the change           | Both tests failed on main                             | `pytest tests/unit/test_design_system_lifecycle.py` before and after     |
