# Plan: SCORE autoscaling generates a HorizontalPodAutoscaler (#2718, behaviour 4)

`charts/score-transformer/generator.py` ignored the autoscaling extension, so a service that asked
for autoscaling ran at a fixed replica count.

- When autoscaling is enabled, the generator writes `hpa.yaml`, an `autoscaling/v2`
  HorizontalPodAutoscaler that targets the generated Deployment.
- It reads `extensions.fawkes.deployment.autoscaling`, the path that
  `docs/reference/score-specification.md` and `templates/golden-path-service/score.yaml` use, and
  falls back to `extensions.fawkes.autoscaling`, the path the existing scenario test pins.
- Defaults: `minReplicas` 2, `maxReplicas` 10, CPU target 70%. A memory target is added only when
  `targetMemoryUtilizationPercentage` is set.
- Disabled or absent autoscaling writes no HPA.

Database, cache and secret resources (behaviour 2) and volumes (behaviour 3) are separate PRs.

## Verification Strategy

```bash
uv run --no-project --python 3.13 --with pytest --with pytest-asyncio --with pyyaml --with jinja2 \
  --with jsonschema --with hypothesis \
  python -m pytest -q tests/unit/test_score_scenarios.py tests/unit/test_score_generator.py
```

- Red first: with the strict `xfail` removed and a new case for the documented path, 2 tests failed
  on `main` with `KeyError: 'hpa.yaml'`. The disabled case passed, as a negative control.
- Green: 30 passed, 2 xfailed (behaviours 2 and 3, still pinned on `main`).
- Rendered `templates/golden-path-service/score.yaml` for `prod` and read the HPA by hand:
  min 2, max 10, CPU 70, memory 80.
- Not verified on a cluster: that metrics-server is present so the HPA can read utilization.
