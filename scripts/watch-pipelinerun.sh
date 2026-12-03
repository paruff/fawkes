#!/usr/bin/env bash
# Wait for a Tekton PipelineRun to finish, then print its result and one line per task
# (task, reason, pod). For a failed task, also print the last lines of its log.
#
# Usage: watch-pipelinerun.sh NAME [--namespace NS] [--context CTX] [--timeout SECONDS] [--interval SECONDS]
# Exit:  0 succeeded, 1 failed, 2 bad usage, 3 timed out.
#
# Run it with run_in_background (or under Monitor): a foreground wait is cut off by the harness.
set -euo pipefail

usage() {
  echo "usage: watch-pipelinerun.sh NAME [--namespace NS] [--context CTX] [--timeout SECONDS] [--interval SECONDS]" >&2
  exit 2
}

name=""
namespace="fawkes"
context=""
timeout=1800
interval=10
while (($#)); do
  case "$1" in
    --namespace)
      namespace="${2:?--namespace needs a value}"
      shift 2
      ;;
    --context)
      context="${2:?--context needs a value}"
      shift 2
      ;;
    --timeout)
      timeout="${2:?--timeout needs a value}"
      shift 2
      ;;
    --interval)
      interval="${2:?--interval needs a value}"
      shift 2
      ;;
    -*) usage ;;
    *)
      [[ -z "$name" ]] && name="$1" || usage
      shift
      ;;
  esac
done
[[ -n "$name" ]] || usage

kc() { kubectl ${context:+--context "$context"} -n "$namespace" "$@"; }
field() { kc get pipelinerun "$name" -o "jsonpath={.status.conditions[0].$1}"; }

deadline=$((SECONDS + timeout))
status="$(field status)"
while [[ -z "$status" || "$status" == "Unknown" ]]; do
  if ((SECONDS >= deadline)); then
    echo "watch-pipelinerun: timed out after ${timeout}s waiting for $name" >&2
    exit 3
  fi
  sleep "$interval"
  status="$(field status)"
done

echo "$name: status=$status reason=$(field reason)"
tasks="$(kc get taskrun -l "tekton.dev/pipelineRun=$name" \
  -o 'jsonpath={range .items[*]}{.metadata.labels.tekton\.dev/pipelineTask} {.status.conditions[0].reason} {.status.podName}{"\n"}{end}')"
echo "$tasks"

while read -r task reason pod; do
  [[ -n "${task:-}" && "$reason" != "Succeeded" && -n "${pod:-}" ]] || continue
  echo "--- $task ($reason): last log lines"
  kc logs "$pod" --all-containers 2>&1 | tail -15 || true
done <<< "$tasks"

[[ "$status" == "True" ]]
