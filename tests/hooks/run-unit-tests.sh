#!/usr/bin/env bash
# Pre-push: the same `pytest tests/unit/` that code-quality.yml runs, so a red unit test
# (version pins, template/reference drift, skill checks) fails here, not in CI.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
PY=python3
[ -x .venv/bin/python ] && PY=.venv/bin/python
"$PY" -m pytest --version > /dev/null 2>&1 || {
  echo "pytest missing: pip install -r requirements-dev.txt in the project venv" >&2
  exit 1
}
exec "$PY" -m pytest tests/unit -q -p no:cacheprovider
