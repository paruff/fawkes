#!/usr/bin/env bash
# Per-service unit coverage table. Report-only unless FAIL_UNDER=<pct> is set.
# Each service runs in a throwaway uv env built from its own requirements files.
set -euo pipefail
command -v uv > /dev/null || {
  echo "uv missing: https://docs.astral.sh/uv/ (prebuilt binary)" >&2
  exit 1
}
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
fail_under="${FAIL_UNDER:-0}"
# Services target 3.13 (Dockerfiles, CI); newer interpreters lack wheels and uv would compile from source.
py="${COVERAGE_PYTHON:-3.13}"
rc=0
printf '| service | stmts | cover |\n|---|---|---|\n'
# With service names as arguments, test only those (the pre-push hook passes the changed ones); with none, test all.
dirs=("$root"/services/*/)
[ "$#" -eq 0 ] || dirs=("${@/#/$root/services/}")
for dir in "${dirs[@]}"; do
  dir="${dir%/}/"
  svc="$(basename "$dir")"
  [ -d "$dir/tests" ] && [ -f "$dir/requirements.txt" ] || continue
  reqs=(--with-requirements requirements.txt)
  [ -f "$dir/requirements-dev.txt" ] && reqs+=(--with-requirements requirements-dev.txt)
  # pytest-cov still prints the TOTAL line when tests fail, so the exit status is what
  # separates "tests passed" from "coverage of a failing run".
  pytest_rc=0
  out="$(cd "$dir" && uv run --no-project --python "$py" "${reqs[@]}" --with pytest-cov python -m pytest tests -q \
    --cov=. --cov-config=/dev/null --cov-report=term -p no:cacheprovider 2>&1)" || pytest_rc=$?
  # Show the failing run's output (stderr, so the table stays clean) or CI names no test.
  [ "$pytest_rc" -eq 0 ] || printf '::group::%s pytest output\n%s\n::endgroup::\n' "$svc" "$out" >&2
  line="$(grep -E '^TOTAL' <<< "$out" || true)"
  if [ -z "$line" ]; then
    echo "| $svc | - | NO RESULT (tests failed to run) |"
    rc=1
    continue
  fi
  stmts="$(awk '{print $2}' <<< "$line")"
  pct="$(awk '{print $NF}' <<< "$line" | tr -d '%')"
  if [ "$pytest_rc" -ne 0 ]; then
    echo "| $svc | $stmts | TESTS FAILED (coverage ${pct}%) |"
    rc=1
    continue
  fi
  echo "| $svc | $stmts | ${pct}% |"
  [ "${pct%.*}" -ge "$fail_under" ] || rc=1
done
exit "$rc"
