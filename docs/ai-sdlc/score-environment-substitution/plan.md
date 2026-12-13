# Plan: substitute ${ENVIRONMENT} for the whole SCORE file (#2931)

`generate_ingress` replaced `${ENVIRONMENT}` in the route host only, so the golden-path template's
container variable `ENVIRONMENT: "${ENVIRONMENT}"` reached the cluster verbatim — the real
environment name never arrived.

`load_score` now substitutes before parsing: `yaml.safe_load(f.read().replace("${ENVIRONMENT}",
self.environment))`. One replacement covers every field any template reads and leaves other `${...}`
placeholders alone. The ingress-local replace stays (it is now a no-op) to keep the diff to one
line.

`test_no_environment_placeholder_survives_in_any_generated_manifest` in
`tests/unit/test_score_scenarios.py` loses its strict `xfail` marker; the other three xfails stay.

## Verification Strategy

```bash
uv run --no-project --python 3.13 --with pytest --with pytest-asyncio --with pyyaml \
  --with jinja2 --with jsonschema --with hypothesis \
  python -m pytest -q tests/unit/test_score_scenarios.py tests/unit/test_score_generator.py
```

- Red first: with the marker removed and the old generator, `1 failed, 26 passed, 3 xfailed` — the
  failing one being the placeholder test.
- After the fix: `27 passed, 3 xfailed`.
- The issue's command omits `hypothesis`, which `tests/unit/test_score_generator.py` imports, so it
  errors at collection; `--with hypothesis` is added here so both files can run together.
