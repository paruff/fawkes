#!/usr/bin/env bash
# Pre-push: the same `pytest tests/unit/` that code-quality.yml runs, so a red unit test
# (version pins, template/reference drift, skill checks) fails here, not in CI.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
PY=python3
# A linked worktree has no .venv of its own. Fall back to the main checkout's: next to .git in a
# normal clone, inside the repo directory in a bare one.
common="$(git rev-parse --path-format=absolute --git-common-dir)"
for venv in .venv "$common/../.venv" "$common/.venv"; do
  if [ -x "$venv/bin/python" ]; then
    PY="$venv/bin/python"
    break
  fi
done
# Tests start plain `python3` children (scripts/*.sh, the hooks-doctor tests). Without this they get the
# system Python, which on macOS is 3.9 and has no yaml, so tests that pass in CI failed here.
case "$PY" in
  */*) PATH="$(cd "$(dirname "$PY")" && pwd):$PATH" && export PATH ;;
esac
"$PY" -m pytest --version > /dev/null 2>&1 || {
  echo "pytest missing: pip install -r requirements-dev.txt in the project venv" >&2
  exit 1
}
exec "$PY" -m pytest tests/unit -q -p no:cacheprovider
