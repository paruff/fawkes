#!/usr/bin/env bash
# Offline tests for tests/hooks/run-unit-tests.sh: which Python the pre-push pytest hook picks.
# A git worktree has no .venv of its own; the hook must find the main checkout's, not fail on "pytest missing".
set -euo pipefail
hook="$(cd "$(dirname "$0")/.." && pwd)/tests/hooks/run-unit-tests.sh"
# Hermetic: a git hook runs with GIT_DIR and friends set, and a default `git init` installs this
# machine's template hooks. Neither may leak into the throwaway repos.
while read -r v; do unset "$v"; done < <(git rev-parse --local-env-vars)
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t
failed=0

fake_venv() { # dir marker: a python that only reports which venv ran
  mkdir -p "$1/bin"
  # Also reports the first PATH entry: tests start plain `python3` children, which must be this venv's.
  printf '#!/usr/bin/env bash\necho "USED:%s"\necho "PATH0:${PATH%%%%:*}"\n' "$2" > "$1/bin/python"
  chmod +x "$1/bin/python"
}
used() { (cd "$1" && bash "$hook" 2>&1 || true) | grep -o 'USED:[a-z-]*' | head -1; }
venv_first() { # dir: does the hook put a .venv/bin first on PATH?
  case "$( (cd "$1" && bash "$hook" 2>&1 || true) | sed -n 's/^PATH0://p' | head -1)" in
    */.venv/bin) echo yes ;;
    *) echo no ;;
  esac
}
check() { # name, got, wanted
  if [ "$2" = "$3" ]; then echo "PASS  $1"; else
    echo "FAIL  $1 (got '${2:-none}', wanted '$3')"
    failed=1
  fi
}

# Normal clone: the main checkout has .venv, the linked worktree does not.
git init -q --template= "$work/clone"
git -C "$work/clone" commit -q --allow-empty -m init
fake_venv "$work/clone/.venv" main-checkout
git -C "$work/clone" worktree add -q "$work/wt" -b wt
check "worktree of a clone uses the main checkout's .venv" "$(used "$work/wt")" "USED:main-checkout"

check "the venv's bin is first on PATH, so child python3 is the venv's" "$(venv_first "$work/wt")" "yes"

# A worktree's own .venv wins over the main checkout's.
fake_venv "$work/wt/.venv" own
check "a worktree's own .venv wins" "$(used "$work/wt")" "USED:own"

# Bare repo: .venv lives inside the bare directory (how this repo is laid out).
git clone -q --bare --template= "$work/clone" "$work/bare.git"
fake_venv "$work/bare.git/.venv" bare-dir
git -C "$work/bare.git" worktree add -q "$work/bwt" -b bwt
check "worktree of a bare repo uses the .venv inside it" "$(used "$work/bwt")" "USED:bare-dir"
exit "$failed"
