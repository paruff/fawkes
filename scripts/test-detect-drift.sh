#!/usr/bin/env bash
# Offline tests for scripts/detect-drift.sh: fake kubectl and curl stand in for the cluster and the webhook.
set -euo pipefail
script="$(cd "$(dirname "$0")" && pwd)/detect-drift.sh"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
mkdir -p "$work/bin"
cat > "$work/bin/kubectl" << 'FAKE'
#!/usr/bin/env bash
case "$1" in
cluster-info | kustomize) exit 0 ;;
diff)
  echo "+drifted: true"
  exit "${FAKE_DIFF_EXIT:-0}"
  ;;
*) exit 1 ;; # get secret: nothing stored
esac
FAKE
cat > "$work/bin/curl" << 'FAKE'
#!/usr/bin/env bash
while [ $# -gt 0 ]; do
  [ "$1" = "-d" ] && printf '%s' "$2" >> "$FAKE_CURL_BODY"
  shift
done
printf '\n200'
FAKE
chmod +x "$work/bin/kubectl" "$work/bin/curl"
failed=0
pass() { echo "PASS  $1"; }
fail() {
  echo "FAIL  $1"
  failed=1
}
run() { # diff exit, extra args... ; sets rc and out, resets the curl capture
  local diff_exit="$1"
  shift
  : > "$work/body"
  rc=0
  out="$(env -u SLACK_WEBHOOK_URL -u MATTERMOST_WEBHOOK_URL PATH="$work/bin:$PATH" \
    FAKE_DIFF_EXIT="$diff_exit" FAKE_CURL_BODY="$work/body" "$script" "$@" 2>&1)" || rc=$?
}

run 0
[ "$rc" -eq 0 ] && pass "no drift exits 0" || fail "no drift exits 0 (got $rc)"

run 1 --webhook-url https://hooks.example/test
[ "$rc" -eq 1 ] && pass "drift exits 1" || fail "drift exits 1 (got $rc)"
if jq -e '.attachments[0].text | contains("+drifted: true")' "$work/body" > /dev/null 2>&1; then
  pass "drift alert is valid JSON carrying the diff"
else fail "drift alert is valid JSON carrying the diff"; fi
if grep -q "Running kubectl diff" "$work/body"; then fail "log lines stay out of the alert text"; else pass "log lines stay out of the alert text"; fi

run 2
[ "$rc" -eq 2 ] && pass "kubectl error exits 2" || fail "kubectl error exits 2 (got $rc)"
[ ! -s "$work/body" ] && pass "no webhook configured sends nothing" || fail "no webhook configured sends nothing"
exit "$failed"
