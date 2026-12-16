#!/usr/bin/env bash
# Offline tests for scripts/detect-drift.sh: fake kubectl and curl stand in for the cluster and the webhook.
set -euo pipefail
script="$(cd "$(dirname "$0")" && pwd)/detect-drift.sh"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
mkdir -p "$work/bin"
cat > "$work/bin/kubectl" << 'FAKE'
#!/usr/bin/env bash
obj='{"apiVersion":"argoproj.io/v1alpha1","kind":"AppProject","metadata":{"name":"x","namespace":"argocd"},"spec":{"description":"x"}}'
case "$1" in
cluster-info) exit 0 ;;
kustomize) echo "kind: Rendered" ;;
create) echo "$obj" ;;
get)
  case "$*" in *secret*) exit 1 ;; esac # get secret: nothing stored
  case "${FAKE_MODE:-same}" in
  same) echo "{\"kind\":\"List\",\"items\":[$obj]}" ;;
  drift)
    echo '{"kind":"List","items":[]}'
    echo 'Error from server (NotFound): appprojects.argoproj.io "x" not found' >&2
    exit 1
    ;;
  error)
    echo 'Error from server (Forbidden): appprojects.argoproj.io is forbidden' >&2
    exit 1
    ;;
  esac
  ;;
*) exit 1 ;; # any other verb, such as diff or apply, is not allowed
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
run() { # cluster mode (same|drift|error), extra args... ; sets rc and out, resets the curl capture
  local mode="$1"
  shift
  : > "$work/body"
  rc=0
  out="$(env -u SLACK_WEBHOOK_URL -u MATTERMOST_WEBHOOK_URL PATH="$work/bin:$PATH" \
    FAKE_MODE="$mode" FAKE_CURL_BODY="$work/body" "$script" "$@" 2>&1)" || rc=$?
}

run same
[ "$rc" -eq 0 ] && pass "no drift exits 0" || fail "no drift exits 0 (got $rc)"

run drift --webhook-url https://hooks.example/test
[ "$rc" -eq 1 ] && pass "drift exits 1" || fail "drift exits 1 (got $rc)"
if jq -e '.attachments[0].text | contains("MISSING AppProject/argocd/x")' "$work/body" > /dev/null 2>&1; then
  pass "drift alert is valid JSON carrying the diff"
else fail "drift alert is valid JSON carrying the diff"; fi
if grep -q "Comparing Git with the live cluster" "$work/body"; then fail "log lines stay out of the alert text"; else pass "log lines stay out of the alert text"; fi

run error
[ "$rc" -eq 2 ] && pass "kubectl error exits 2" || fail "kubectl error exits 2 (got $rc)"
[ ! -s "$work/body" ] && pass "no webhook configured sends nothing" || fail "no webhook configured sends nothing"
exit "$failed"
