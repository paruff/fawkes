#!/usr/bin/env bash
# scripts/hooks-env.sh — one Python environment for the commit and push hooks.
#
# The hooks need pytest and PyYAML (hooks-doctor, artifact-chain, CI parity, the unit-test hook)
# and the pinned mkdocs and mkdocs-material (the pre-push docs build). A fresh worktree has none
# of them on PATH, and the failures read like `No module named 'yaml'` or `... 'material'`.
# This builds ONE venv, `.venv-hooks` in the main checkout (found through the git common dir, so
# every worktree shares it), from the pinned files only (ADR-034):
#   requirements-dev.txt  + the two mkdocs lines of requirements.txt.
#
# Usage:  scripts/hooks-env.sh                 build or update the venv, then say how to use it
#         scripts/hooks-env.sh --print-path    print the `export PATH=...` line and nothing else
#         eval "$(scripts/hooks-env.sh --print-path)"   put it on PATH for this shell
# Needs: uv. Python 3.14 first, as for every Fawkes venv. Network, to install the pins.
set -euo pipefail

common="$(git rev-parse --path-format=absolute --git-common-dir)"
main="$(dirname "$common")"
venv="$main/.venv-hooks"
print_path() { printf 'export PATH="%s/bin:$PATH"\n' "$venv"; }

case "${1:-}" in
  --print-path)
    print_path
    exit 0
    ;;
  -h | --help)
    sed -n '2,/^set -euo/p' "$0" | sed '$d; s/^# \{0,1\}//'
    exit 0
    ;;
  "") ;;
  *)
    echo "hooks-env: unknown option '$1' (try --help)" >&2
    exit 2
    ;;
esac

root="$(git rev-parse --show-toplevel)"
command -v uv > /dev/null || {
  echo "hooks-env: uv is not installed (brew install uv)" >&2
  exit 1
}

pins="$(mktemp)"
trap 'rm -f "$pins"' EXIT
grep -E '^mkdocs(-material)?==' "$root/requirements.txt" > "$pins" || {
  echo "hooks-env: no pinned mkdocs lines in requirements.txt" >&2
  exit 1
}

[[ -x "$venv/bin/python" ]] || uv venv --python 3.14 "$venv"
uv pip install --python "$venv/bin/python" -r "$root/requirements-dev.txt" -r "$pins"

echo "✅ hooks environment ready: $venv"
echo "Use it in this shell:  eval \"\$(scripts/hooks-env.sh --print-path)\""
