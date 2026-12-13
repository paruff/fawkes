#!/usr/bin/env bash
# Offline tests for scripts/hook-trailer.sh: the commit-msg trailer that proves hooks ran, and the CI check for it.
set -euo pipefail
script="$(cd "$(dirname "$0")" && pwd)/hook-trailer.sh"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
failed=0
check() { # name, then the command that must succeed (never a bare [ ] under set -e: it would abort the run)
  local name="$1"
  shift
  if "$@" > /dev/null 2>&1; then echo "PASS  $name"; else
    echo "FAIL  $name"
    failed=1
  fi
}
lacks() { ! grep -qE "$1" <<< "$2"; }
count_is() { [ "$(grep -c "$1" "$3")" -eq "$2" ]; }

# add: appends the trailer once, keeps other trailers, ignores editor comment lines.
msg="$work/msg"
printf 'feat(x): add y\n\nBody text.\n\nCo-Authored-By: A <a@example.com>\n' > "$msg"
"$script" add "$msg"
"$script" add "$msg"
check "add appends the trailer once, even when run twice" count_is '^Hooks-Run: pre-commit$' 1 "$msg"
check "add keeps existing trailers" grep -q '^Co-Authored-By: A <a@example.com>$' "$msg"
check "add leaves the subject alone" grep -qx 'feat(x): add y' "$msg"
printf 'fix: z\n\n# Please enter the commit message\n# Lines starting with # are ignored\n' > "$msg"
"$script" add "$msg"
check "add works on an editor template with comment lines" count_is '^Hooks-Run: pre-commit$' 1 "$msg"
check "add leaves the subject alone on a template" grep -qx 'fix: z' "$msg"

# check: reads the PR commits JSON from gh api; warns once for the one human commit without the trailer.
commits="$work/commits.json"
cat > "$commits" << 'JSON'
[
 {"sha":"1111111aaaaaaa","commit":{"message":"feat: has trailer\n\nHooks-Run: pre-commit"},"author":{"login":"phil","type":"User"},"committer":{"login":"phil"},"parents":[{}]},
 {"sha":"2222222bbbbbbb","commit":{"message":"feat: no trailer"},"author":{"login":"phil","type":"User"},"committer":{"login":"phil"},"parents":[{}]},
 {"sha":"3333333ccccccc","commit":{"message":"chore(deps): bump x"},"author":{"login":"dependabot[bot]","type":"Bot"},"committer":{"login":"web-flow"},"parents":[{}]},
 {"sha":"4444444ddddddd","commit":{"message":"Merge branch 'main' into feat"},"author":{"login":"phil","type":"User"},"committer":{"login":"phil"},"parents":[{},{}]},
 {"sha":"5555555eeeeeee","commit":{"message":"docs: edited in the browser"},"author":{"login":"phil","type":"User"},"committer":{"login":"web-flow"},"parents":[{}]},
 {"sha":"6666666fffffff","commit":{"message":"chore(main): release 1.2.3"},"author":{"login":"phil","type":"User"},"committer":{"login":"phil"},"parents":[{}]},
 {"sha":"7777777ggggggg","commit":{"message":"fix: no github user"},"author":null,"committer":null,"parents":[{}]}
]
JSON
out="$("$script" check < "$commits")"
printf '%s\n' "$out" > "$work/out"
check "check warns for each human commit without the trailer" count_is '^::warning' 2 "$work/out"
check "check names a commit that lacks the trailer" grep -q 2222222 "$work/out"
check "check names a commit with no github user" grep -q 7777777 "$work/out"
check "trailer, bot, merge, web editor and release commits are exempt" lacks '1111111|3333333|4444444|5555555|6666666' "$out"
"$script" check <<< '[]' > "$work/empty"
check "no commits, no output, exit 0" test ! -s "$work/empty"
# gh api --paginate prints one array per page
printf '[{"sha":"8888888hhhhhhh","commit":{"message":"feat: p1"},"author":{"login":"p","type":"User"},"committer":{"login":"p"},"parents":[{}]}]\n[{"sha":"9999999iiiiiii","commit":{"message":"feat: p2"},"author":{"login":"p","type":"User"},"committer":{"login":"p"},"parents":[{}]}]\n' | "$script" check > "$work/pages"
check "check reads several pages of gh api output" count_is '^::warning' 2 "$work/pages"
exit "$failed"
