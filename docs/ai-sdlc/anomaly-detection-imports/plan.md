# Plan: fix the anomaly-detection imports (#2715)

`app/main.py` (four places) and `app/detector.py` imported `from .models import detector`, which
resolves to `app/models`. The Dockerfile copies `models/` beside `app/`, so inside the image the
import failed: models never initialised, `/ready` stayed 503, `/api/v1/models` answered 500 and the
detection loop died on start.

The five imports now read `from models import detector`, matching the layout the Dockerfile already
has (and the imports the tests already used). Nothing is moved. The two strict `xfail` markers and
the `PACKAGING_BUG` text in `tests/unit/test_app.py` are gone; the third xfail there belongs to
issue #2716 and stays.

## Verification Strategy

```bash
cd services/anomaly-detection && uv run --no-project --python 3.13 \
  --with-requirements requirements.txt --with-requirements requirements-dev.txt \
  python -m pytest -q tests
docker build -t anomaly-detection:check services/anomaly-detection
docker run --rm anomaly-detection:check python -c 'from fastapi.testclient import TestClient; \
  from app.main import app; r = TestClient(app).get("/api/v1/models"); print(r.status_code); \
  raise SystemExit(r.status_code != 200)'
```

- Red first: markers removed, imports untouched → `2 failed, 71 passed, 1 xfailed` — the two being
  `test_health_reports_models_loaded_once_initialised` and `test_models_endpoint_lists_the_algorithms`.
- After the import change: `73 passed, 1 xfailed`.
- In the built image: `200`, so the failure was the import, not the tests' environment.
- The issue's original ask for an import smoke test in CI would be a workflow change; the
  `docker run` line above is the substitute.
