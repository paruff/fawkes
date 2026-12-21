#!/usr/bin/env bash
# Nightly LAN smoke report: every tests/smoke file against the LAN k3s, to see which hold there before
# they join the release gate (scripts/test-live-lan.sh). Called by .github/workflows/lan-smoke-report.yml.
# Test failures are the report and exit 0; a run that tested nothing (pytest exit 2-5, or no results)
# exits non-zero so it never looks green. Prints test names and counts only, no hosts: the logs are public.
# Usage: LAN_CONTEXT=k3s-lan ./scripts/test-live-lan-report.sh
set -euo pipefail

ctx="${LAN_CONTEXT:-k3s-lan}"
work="$(mktemp -d "${TMPDIR:-/tmp}/fawkes-lan-report.XXXXXX")"
trap 'rm -rf "$work"' EXIT
kc="$work/kubeconfig"
junit="$work/junit.xml"
umask 077
kubectl config view --minify --flatten --context "$ctx" > "$kc"

started="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
set +e
REQUIRED_APPS_FILE="${REQUIRED_APPS_FILE:-scripts/lib/lan-required-apps.txt}" KUBECONFIG="$kc" \
  pytest tests/smoke -m smoke -v --junitxml="$junit"
rc=$?
set -e

# The status page's report for this run (#3417), written before any exit so a run that tested nothing shows red.
if [[ -n "${SUITE_REPORT_DIR:-}" ]]; then
  run_url=""
  [[ -n "${GITHUB_RUN_ID:-}" ]] && run_url="${GITHUB_SERVER_URL}/${GITHUB_REPOSITORY}/actions/runs/${GITHUB_RUN_ID}"
  python3 "$(dirname "$0")/write-suite-report.py" --suite lan-smoke-report --environment k3s-lan \
    --junit "$junit" --run-url "$run_url" --started-at "$started" --pytest-exit "$rc" --out-dir "$SUITE_REPORT_DIR"
fi

if ((rc > 1)); then
  echo "::error::pytest exited $rc: the smoke tests did not run, so there is nothing to report"
  exit "$rc"
fi
if [[ ! -s "$junit" ]]; then
  echo "::error::pytest exited $rc but wrote no results ($junit), so there is nothing to report"
  exit 1
fi

python3 - "$junit" "${GITHUB_STEP_SUMMARY:-/dev/stdout}" << 'PY'
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict

counts = defaultdict(lambda: [0, 0, 0])  # passed, failed (incl. errors), skipped
for case in ET.parse(sys.argv[1]).iter("testcase"):
    name = case.get("file")
    if not name:  # xunit2 has no file attribute: tests.smoke.test_x[.TestClass] -> tests/smoke/test_x.py
        parts = case.get("classname", "?").split(".")
        cut = next((i for i, part in enumerate(parts) if part.startswith("test_")), len(parts) - 1)
        name = "/".join(parts[: cut + 1]) + ".py"
        if not name.startswith("tests/"):  # pytest's rootdir is tests/ (tests/pytest.ini)
            name = "tests/" + name
    if case.find("failure") is not None or case.find("error") is not None:
        counts[name][1] += 1
    elif case.find("skipped") is not None:
        counts[name][2] += 1
    else:
        counts[name][0] += 1

lines = ["## LAN smoke report (not a gate)", "", "| File | Passed | Failed | Skipped |", "| --- | --- | --- | --- |"]
lines += [f"| {name} | {p} | {f} | {s} |" for name, (p, f, s) in sorted(counts.items())]
lines.append("")
lines.append("A file with no failures and no skips is a candidate for scripts/test-live-lan.sh.")
with open(sys.argv[2], "a", encoding="utf-8") as out:
    out.write("\n".join(lines) + "\n")
PY
echo "LAN smoke report written (pytest exit $rc; failures are reported, not gated)"
