#!/usr/bin/env bash
# Offline tests for scripts/coverage-services.sh: a fake uv stands in for the service test runs.
set -euo pipefail
script="$(cd "$(dirname "$0")" && pwd)/coverage-services.sh"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
mkdir -p "$work/scripts" "$work/bin" "$work/services/demo/tests" "$work/services/other/tests"
cp "$script" "$work/scripts/"
touch "$work/services/demo/requirements.txt" "$work/services/other/requirements.txt"
printf '#!/usr/bin/env bash\necho "FAILED tests/test_demo.py::test_boom"\necho "TOTAL 10 1 90%%"\nexit "${FAKE_PYTEST_EXIT:-0}"\n' > "$work/bin/uv"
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
# A failing service must show which test failed, or CI names nothing.
out="$(PATH="$work/bin:$PATH" FAKE_PYTEST_EXIT=1 FAIL_UNDER=60 "$work/scripts/coverage-services.sh" 2>&1 || true)"
if grep -q "test_demo.py::test_boom" <<< "$out"; then echo "PASS  failing run shows pytest output"; else
  echo "FAIL  failing run hides pytest output"
  failed=1
fi
out="$(PATH="$work/bin:$PATH" FAKE_PYTEST_EXIT=0 FAIL_UNDER=60 "$work/scripts/coverage-services.sh" 2>&1 || true)"
if grep -q "test_boom" <<< "$out"; then
  echo "FAIL  passing run should stay quiet"
  failed=1
else echo "PASS  passing run stays quiet"; fi
# Named services: only those run, so a pre-push hook can test just the changed ones (#2754).
out="$(PATH="$work/bin:$PATH" FAKE_PYTEST_EXIT=0 FAIL_UNDER=60 "$work/scripts/coverage-services.sh" demo 2>&1 || true)"
if grep -q "| demo |" <<< "$out" && ! grep -q "| other |" <<< "$out"; then echo "PASS  a named service runs alone"; else
  echo "FAIL  a named service should run alone"
  failed=1
fi
out="$(PATH="$work/bin:$PATH" FAKE_PYTEST_EXIT=0 FAIL_UNDER=60 "$work/scripts/coverage-services.sh" 2>&1 || true)"
if grep -q "| demo |" <<< "$out" && grep -q "| other |" <<< "$out"; then echo "PASS  no names runs every service"; else
  echo "FAIL  no names should run every service"
  failed=1
fi
exit "$failed"
