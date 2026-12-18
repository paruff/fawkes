#!/usr/bin/env bats
# Regression: a failing plane check must still write its JSON report (audit 2026-12-18).
#
# Each case runs inside a function, not at the top level of `bash -c`. CI measures coverage with
# kcov, which traces every child bash with PS4='kcov@${BASH_SOURCE}@${LINENO}@'. Once a plane is
# sourced, its `set -u` is on, and BASH_SOURCE is unset at the top level of `bash -c`, so the next
# top-level command dies with "BASH_SOURCE: unbound variable" before main writes a report.

setup() {
  REPO_ROOT="$(cd "$BATS_TEST_DIRNAME/../../.." && pwd)"
  WORK="$BATS_TEST_TMPDIR"
}

@test "gitops plane writes a report before exiting on failure" {
  run bash -c '
    plane() {
      cd "$1" || exit
      source "$2/scripts/validate-golden-path-gitops.sh"
      check_cluster_access() { return 0; }
      check_application_status() { return 1; }
      main
    }
    plane "$@"
  ' _ "$WORK" "$REPO_ROOT"
  [ "$status" -eq 1 ]
  ls "$WORK"/reports/golden-path-gitops-*.json > /dev/null
}

@test "observability plane writes a report before exiting on failure" {
  run bash -c '
    plane() {
      cd "$1" || exit
      source "$2/scripts/validate-golden-path-observability.sh"
      generate_traffic() { :; }
      check_tempo_traces() { return 1; }
      main
    }
    plane "$@"
  ' _ "$WORK" "$REPO_ROOT"
  [ "$status" -eq 1 ]
  ls "$WORK"/reports/golden-path-observability-*.json > /dev/null
}

@test "security plane writes a report before exiting on failure" {
  run bash -c '
    plane() {
      cd "$1" || exit
      source "$2/scripts/validate-golden-path-security.sh"
      check_cluster_access() { return 0; }
      check_live_image_signature() { return 1; }
      main
    }
    plane "$@"
  ' _ "$WORK" "$REPO_ROOT"
  [ "$status" -eq 1 ]
  ls "$WORK"/reports/golden-path-security-*.json > /dev/null
}

@test "resources plane writes a report before exiting on failure" {
  run bash -c '
    plane() {
      cd "$1" || exit
      source "$2/scripts/validate-golden-path-resources.sh"
      check_cluster_access() { return 0; }
      check_resource_requests_limits() { return 1; }
      main
    }
    plane "$@"
  ' _ "$WORK" "$REPO_ROOT"
  [ "$status" -eq 1 ]
  ls "$WORK"/reports/golden-path-resources-*.json > /dev/null
}
