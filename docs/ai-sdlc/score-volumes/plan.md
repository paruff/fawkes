# Plan: a SCORE volume is mounted in the Deployment (#2718, behaviour 3)

`charts/score-transformer/generator.py` generated a PersistentVolumeClaim for each `volume`
resource, but `templates/deployment.yaml.j2` had no `volumes` or `volumeMounts`, so nothing used it.

- The pod gets one `volumes` entry per volume resource, claiming the PVC the generator already
  writes (`<app>-<resource>`).
- Every container mounts it at `properties.mountPath`, which
  `docs/reference/score-specification.md` requires, or at `/data/<resource>` when it is missing, as
  the owner decided on 2026-12-10 in #2718.

Database, cache and secret resources (behaviour 2) and autoscaling (behaviour 4) are separate PRs.

## Verification Strategy

```bash
uv run --no-project --python 3.13 --with pytest --with pytest-asyncio --with pyyaml --with jinja2 \
  --with jsonschema --with hypothesis \
  python -m pytest -q tests/unit/test_score_scenarios.py tests/unit/test_score_generator.py
```

- Red first: with the strict `xfail` removed and a new case for the claim and both mount paths,
  3 tests failed on `main` (no `volumeMounts`, no `volumes`).
- Green: 30 passed, 2 xfailed (behaviours 2 and 4, still pinned on `main`).
- Rendered `templates/golden-path-service/score.yaml` for `staging` and read the `storage` volume
  and its mount at `/app/uploads` by hand.
- Not verified on a cluster: that the PVC binds with the `standard` storage class on AKS.
