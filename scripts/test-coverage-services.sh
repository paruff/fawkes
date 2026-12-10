#!/usr/bin/env bash
# Offline tests for scripts/coverage-services.sh: a fake uv stands in for the service test runs.
set -euo pipefail
script="$(cd "$(dirname "$0")" && pwd)/coverage-services.sh"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
mkdir -p "$work/scripts" "$work/bin" "$work/services/demo/tests"
cp "$script" "$work/scripts/"
touch "$work/services/demo/requirements.txt"
printf '#!/usr/bin/env bash\necho "TOTAL 10 1 90%%"\nexit "${FAKE_PYTEST_EXIT:-0}"\n' > "$work/bin/uv"
chmod +x "$work/bin/uv"
failed=0
check() { # name, fake pytest exit, floor, expected exit
  local rc=0
  PATH="$work/bin:$PATH" FAKE_PYTEST_EXIT="$2" FAIL_UNDER="$3" "$work/scripts/coverage-services.sh" > /dev/null 2>&1 || rc=1
  if [ "$rc" -eq "$4" ]; then echo "PASS  $1"; else
    echo "FAIL  $1 (exit $rc, wanted $4)"
    failed=1
  fi
}
check "passing tests above the floor" 0 60 0
check "passing tests below the floor" 0 95 1
check "failing tests above the floor" 1 60 1
exit "$failed"
