#!/usr/bin/env bash
# scripts/test-check-pr-size.sh — proves scripts/check-pr-size.sh counts changed
# lines against a base ref, excludes lockfiles, follows renames, and fails over
# the limit. Each scenario is a throwaway git repo; nothing here is touched.
set -euo pipefail
cd "$(dirname "$0")/.."
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_PREFIX GIT_COMMON_DIR

CHECK="$PWD/scripts/check-pr-size.sh"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
pass=0 fail=0

new_repo() {
  local repo="$work/$1"
  mkdir -p "$repo"
  git -C "$repo" init -q -b main
  git -C "$repo" config user.email t@example.invalid
  git -C "$repo" config user.name t
  seq 1 300 > "$repo/big.txt"
  echo x > "$repo/README.md"
  git -C "$repo" add -A && git -C "$repo" commit -qm init
  git -C "$repo" switch -qc pr
  echo "$repo"
}

# expect <name> <repo> <want-exit> <output-substring>
expect() {
  local name=$1 repo=$2 want=$3 needle=$4 out rc=0
  out="$(cd "$repo" && bash "$CHECK" main HEAD 2>&1)" || rc=$?
  if [ "$rc" -eq "$want" ] && grep -qF -- "$needle" <<< "$out"; then
    echo "PASS  $name"
    pass=$((pass + 1))
  else
    echo "FAIL  $name (exit $rc, want $want, needle '$needle')"
    echo "$out"
    fail=$((fail + 1))
  fi
}

r=$(new_repo small)
seq 1 50 > "$r/a.txt"
git -C "$r" add -A && git -C "$r" commit -qm a
expect "small change passes" "$r" 0 "50 lines changed"

r=$(new_repo over)
seq 1 401 > "$r/a.txt"
git -C "$r" add -A && git -C "$r" commit -qm a
expect "401 lines fails with split advice" "$r" 1 "Split this"

r=$(new_repo exact)
seq 1 400 > "$r/a.txt"
git -C "$r" add -A && git -C "$r" commit -qm a
expect "exactly 400 passes" "$r" 0 "400 lines changed"

r=$(new_repo lock)
seq 1 900 > "$r/package-lock.json"
seq 1 10 > "$r/a.txt"
git -C "$r" add -A && git -C "$r" commit -qm a
expect "lockfile excluded" "$r" 0 "10 lines changed"

r=$(new_repo rename)
git -C "$r" mv big.txt moved.txt
git -C "$r" commit -qm mv
expect "pure rename counts zero" "$r" 0 "0 lines changed"

r=$(new_repo docs)
seq 1 30 > "$r/docs.md"
git -C "$r" add -A && git -C "$r" commit -qm d
expect "docs-only change counted" "$r" 0 "30 lines changed"

echo "passed=$pass failed=$fail"
[ "$fail" -eq 0 ]
