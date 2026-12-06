#!/usr/bin/env bash
# scripts/test-hooks-doctor.sh — proves scripts/hooks-doctor.sh fails on a clone
# without installed hooks, on an unpinned hook, and passes on a clean one.
set -euo pipefail
cd "$(dirname "$0")/.."
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_PREFIX GIT_COMMON_DIR

DOCTOR="$PWD/scripts/hooks-doctor.sh"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
pass=0 fail=0

new_repo() {
  local repo="$work/$1"
  mkdir -p "$repo"
  git -C "$repo" init -q -b main
  cat > "$repo/.pre-commit-config.yaml" << YAML
default_install_hook_types: [pre-commit, commit-msg, pre-push]
repos:
  - repo: https://example.invalid/x
    rev: $2
    hooks:
      - id: demo
        additional_dependencies: ["$3"]
YAML
  printf 'local-only: []\nci-only: []\n' > "$repo/.shift-left.yml"
  echo "$repo"
}
install_hooks() {
  for h in pre-commit commit-msg pre-push; do
    printf '#!/bin/sh\n' > "$1/.git/hooks/$h"
    chmod +x "$1/.git/hooks/$h"
  done
}
# expect <name> <repo> <want-exit> <output-substring>
expect() {
  local out rc=0
  out="$(cd "$2" && bash "$DOCTOR" 2>&1)" || rc=$?
  if [[ $rc -eq $3 && $out == *"$4"* ]]; then
    pass=$((pass + 1))
    echo "  ok   $1"
  else
    fail=$((fail + 1))
    echo "  FAIL $1 (exit $rc, wanted $3 with '$4')"
    echo "$out" | sed 's/^/       /'
  fi
}

r="$(new_repo no-hooks v1.0.0 'dep==1.0')"
expect "no hooks installed fails" "$r" 1 "not installed"
r="$(new_repo unpinned-rev main 'dep==1.0')"
install_hooks "$r"
expect "branch rev fails" "$r" 1 "not pinned"
r="$(new_repo unpinned-dep v1.0.0 'dep>=1.0')"
install_hooks "$r"
expect "unpinned dependency fails" "$r" 1 "not pinned"
r="$(new_repo clean v1.0.0 'dep==1.0')"
install_hooks "$r"
expect "clean clone passes and maps stages" "$r" 0 "demo"

echo "hooks-doctor: $pass passed, $fail failed"
[[ $fail -eq 0 ]] && echo "✅ all hooks-doctor scenarios passed"
exit "$fail"
