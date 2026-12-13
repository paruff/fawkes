#!/usr/bin/env bash
# scripts/hook-trailer.sh — prove a commit was made with the git hooks installed (#2757).
#
#   add <msgfile>   commit-msg hook: append "Hooks-Run: pre-commit" unless the message has it.
#   check           CI: read `gh api --paginate .../pulls/N/commits` JSON on stdin and print a
#                   ::warning for each commit without the trailer. Always exits 0 (warn only,
#                   by the owner's decision of 2026-12-10); making it fail is a separate decision.
#
# A clone without hooks leaves no trace otherwise. Exempt from check: merge commits, bot authors,
# commits made in the GitHub web editor (committer web-flow) and release-please's release commits.
set -euo pipefail

trailer="Hooks-Run: pre-commit"

case "${1:-}" in
  add)
    msgfile="${2:?usage: hook-trailer.sh add <msgfile>}"
    git interpret-trailers --in-place --if-exists doNothing --trailer "$trailer" "$msgfile"
    ;;
  check)
    # Slurp so several pages (one JSON array each) read as one list.
    jq -r --arg trailer "$trailer" -s '
    add // []
    | .[]
    | (.commit.message // "") as $msg
    | ($msg | split("\n")[0]) as $subject
    | select(
        (.parents | length) <= 1
        and (($msg | test("(^|\n)" + $trailer + "(\n|$)")) | not)
        and ($subject | startswith("Merge ") | not)
        and ($subject | test("^chore\\(main\\): release ") | not)
        and ((.author.type // "") != "Bot")
        and (((.author.login // "") | endswith("[bot]")) | not)
        and ((.committer.login // "") != "web-flow")
      )
    | "::warning title=Commit made without hooks::\(.sha[0:8]) \"\($subject)\" has no \"\($trailer)\" trailer, so the git hooks did not run on it. Run make pre-commit-setup."
  '
    ;;
  *)
    echo "usage: hook-trailer.sh add <msgfile> | check" >&2
    exit 2
    ;;
esac
