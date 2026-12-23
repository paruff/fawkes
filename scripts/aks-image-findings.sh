#!/usr/bin/env bash
# List every image running in a cluster and its open HIGH or CRITICAL findings (#3054, AC-BETA-06).
#
# Usage: scripts/aks-image-findings.sh [--context <kube-context>] [--accepted <file>] [--release-gate]
#   --context   kube context to read (default: fawkes-dev-aks)
#   --accepted  the owner's acceptance list (default: docs/reference/accepted-image-findings.md)
#   --release-gate  apply the 0.4 rule (AC-BETA-06): a high or critical finding blocks in an image Fawkes
#               builds (ghcr.io/paruff, ghcr.io/ufawkes), only a critical one does in any other image, and
#               images of finished pods are left out. The rest is printed, marked "does not block".
#
# Reads pods only; changes nothing. Needs kubectl, trivy, jq and awk on PATH.
# Every finding is printed. One on the acceptance list is marked "accepted until <date>" and does
# not fail the run until that review date passes; then it is marked "acceptance expired" and fails.
# Exit codes: 0 no finding that is not accepted (with --release-gate: none that blocks), 1 findings, 2 an image could not be scanned or the
# acceptance list is unreadable (an image that cannot be scanned is never a pass).
# Images are read from their registry (--image-src remote): no Docker daemon needed, same answer anywhere.
# TRIVY_PLATFORM sets the image platform to scan (default linux/amd64, what AKS nodes run).
set -euo pipefail

context="fawkes-dev-aks"
accepted_file="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/docs/reference/accepted-image-findings.md"
gate=0
while [ $# -gt 0 ]; do
  case "$1" in
    --context)
      context="${2:?--context needs a value}"
      shift 2
      ;;
    --accepted)
      accepted_file="${2:?--accepted needs a value}"
      shift 2
      ;;
    --release-gate)
      gate=1
      shift
      ;;
    *)
      echo "unknown argument: $1" >&2
      exit 2
      ;;
  esac
done

for tool in kubectl trivy jq awk; do
  command -v "$tool" > /dev/null || {
    echo "missing tool: $tool" >&2
    exit 2
  }
done

[ -r "$accepted_file" ] || {
  echo "cannot read the acceptance list $accepted_file" >&2
  exit 2
}

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

# Rows of the Markdown table that start with an image in backticks:
# | `image` | finding | package | accepted YYYY-MM-DD | review by YYYY-MM-DD | why |
# The package may be name@version. An image with no tag covers every build of it, so it needs the version.
# Written out as: image (Docker Hub prefix removed), finding, package, review date, image as written.
if ! awk -F'|' -v file="$accepted_file" '
  function trim(s) { gsub(/^[ \t]+|[ \t]+$/, "", s); return s }
  function norm(i) { sub(/^(index\.)?docker\.io\//, "", i); sub(/^library\//, "", i); return i }
  function untagged(i) { sub(/^.*\//, "", i); return i !~ /[:@]/ }
  function bad(why) { printf "bad row in acceptance list %s line %d (%s): %s\n", file, FNR, why, $0 > "/dev/stderr"; failed = 1 }
  /^\| `/ {
    if (NF != 8) { bad("needs 6 columns"); next }
    image = trim($2); gsub(/`/, "", image)
    id = trim($3); pkg = trim($4); from = trim($5); review_by = trim($6); why = trim($7)
    date = "^[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]$"
    if (image == "" || id == "" || pkg == "") { bad("image, finding and package are required"); next }
    if (pkg ~ /@$/) { bad("the package version after @ is empty"); next }
    if (untagged(image) && pkg !~ /.@[^@\/]+$/) { bad("an image with no tag needs package@version"); next }
    if (from !~ date || review_by !~ date) { bad("dates must be YYYY-MM-DD"); next }
    if (why == "") { bad("a reason is required"); next }
    print norm(image) "\t" id "\t" pkg "\t" review_by "\t" image
  }
  END { exit failed }
' "$accepted_file" > "$work/accepted.tsv"; then
  exit 2
fi

platform="${TRIVY_PLATFORM:-linux/amd64}"
list='{range .items[*]}{range .spec.initContainers[*]}{.image}{"\n"}{end}{range .spec.containers[*]}{.image}{"\n"}{end}{end}'

set -- get pods -A
[ "$gate" -eq 0 ] || set -- "$@" --field-selector 'status.phase!=Succeeded,status.phase!=Failed'
images=$(kubectl --context "$context" "$@" -o jsonpath="$list" | sort -u | sed '/^$/d')
[ -n "$images" ] || {
  echo "no images found in context $context" >&2
  exit 2
}

errors=0
count=0
while IFS= read -r image; do
  count=$((count + 1))
  if ! report=$(trivy image --quiet --image-src remote --platform "$platform" --severity HIGH,CRITICAL --format json "$image" 2>&1); then
    echo "cannot scan $image: $report" >&2
    errors=$((errors + 1))
    continue
  fi
  lines=$(printf '%s' "$report" | jq -r --arg image "$image" \
    '.Results[]? | .Vulnerabilities[]? | [$image, .VulnerabilityID, .Severity, .PkgName, .InstalledVersion // ""] | @tsv')
  [ -z "$lines" ] || printf '%s\n' "$lines" >> "$work/findings.tsv"
done <<< "$images"
touch "$work/findings.tsv"

# Mark each finding that is on the list; report list entries this run did not see.
today=$(date -u +%F)
awk -F'\t' -v today="$today" -v gate="$gate" '
  function norm(i) { sub(/^(index\.)?docker\.io\//, "", i); sub(/^library\//, "", i); return i }
  function repo(i) { sub(/@.*$/, "", i); sub(/:[^:\/]*$/, "", i); return i }
  FILENAME == ARGV[1] { key = $1 FS $2 FS $3; review_by[key] = $4; shown[key] = $5; next }
  {
    line = $1 FS $2 FS $3 FS $4
    image = norm($1)
    n = split(image SUBSEP repo(image), images, SUBSEP)
    until = ""
    for (i = 1; i <= n; i++) for (v = 0; v <= 1; v++) {
      key = images[i] FS $2 FS $4 (v ? "@" $5 : "")
      if (!(key in review_by)) continue
      seen[key] = 1
      if (review_by[key] > until) until = review_by[key]
    }
    if (until >= today) { print line "\taccepted until " until; next }
    if (until != "") line = line "\tacceptance expired " until
    if (gate && $3 != "CRITICAL" && tolower($1) !~ /^ghcr\.io\/(paruff|ufawkes)\//) line = line "\tdoes not block"
    print line
  }
  END {
    for (key in review_by) if (!(key in seen)) {
      split(key, k, FS)
      printf "accepted finding not seen in this run: %s %s %s\n", shown[key], k[2], k[3] > "/dev/stderr"
    }
  }
' "$work/accepted.tsv" "$work/findings.tsv" > "$work/marked.tsv"

cat "$work/marked.tsv"
accepted=$(grep -c $'\taccepted until ' "$work/marked.tsv" || true)
findings=$(($(wc -l < "$work/marked.tsv") - accepted))

if [ "$gate" -eq 1 ]; then
  other=$(grep -c $'\tdoes not block$' "$work/marked.tsv" || true)
  findings=$((findings - other))
  echo "scanned $count images in $context: $findings findings block the release, $other high in third-party images do not, $accepted accepted, $errors not scanned"
else
  echo "scanned $count images in $context: $findings high or critical findings not accepted, $accepted accepted, $errors not scanned"
fi
[ "$errors" -eq 0 ] || exit 2
[ "$findings" -eq 0 ] || exit 1
