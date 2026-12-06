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

# A PATH tool whose version differs from .hook-tools must fail; a match must pass.
r="$(new_repo tool-drift v1.0.0 'dep==1.0')"
install_hooks "$r"
mkdir -p "$work/bin"
printf '#!/bin/sh\necho "faketool 1.2.3"\n' > "$work/bin/faketool"
chmod +x "$work/bin/faketool"
printf 'faketool 9.9.9 faketool --version\n' > "$r/.hook-tools"
PATH="$work/bin:$PATH" expect "tool version drift fails" "$r" 1 "version drift"
printf 'faketool 1.2.3 faketool --version\n' > "$r/.hook-tools"
PATH="$work/bin:$PATH" expect "matching tool version passes" "$r" 0 "faketool 1.2.3"
printf 'faketool 1.2 faketool --version\n' > "$r/.hook-tools"
PATH="$work/bin:$PATH" expect "prefix of a longer version fails" "$r" 1 "version drift"
printf 'nosuchtool 1.0 nosuchtool --version\n' > "$r/.hook-tools"
expect "absent tool fails" "$r" 1 "absent"

echo "hooks-doctor: $pass passed, $fail failed"
[[ $fail -eq 0 ]] && echo "✅ all hooks-doctor scenarios passed"
exit "$fail"
