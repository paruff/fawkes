#!/usr/bin/env bash
# Run mypy or pylint over test files with the project venv, the same tools code-quality.yml
# runs over tests/unit (#3291). The tests import pytest, yaml and more, so the tool has to
# run where requirements-dev.txt is installed; this finds that venv, also from a worktree.
#
# Usage: run-test-linter.sh <mypy|pylint> [tool args...] <files...>
set -euo pipefail

tool="${1:?usage: run-test-linter.sh <mypy|pylint> [args...] <files...>}"
shift

cd "$(git rev-parse --show-toplevel)"
PY=python3
common="$(git rev-parse --path-format=absolute --git-common-dir)"
for venv in .venv "$common/../.venv" "$common/.venv"; do
  if [ -x "$venv/bin/python" ]; then
    PY="$venv/bin/python"
    break
  fi
done
"$PY" -m "$tool" --version > /dev/null 2>&1 || {
  echo "$tool missing: pip install -r requirements-dev.txt in the project venv" >&2
  exit 1
}
exec "$PY" -m "$tool" "$@"
