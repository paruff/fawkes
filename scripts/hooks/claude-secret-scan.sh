#!/usr/bin/env bash
# claude-secret-scan.sh: Claude Code PreToolUse (Bash) secret gate (#2509).
# For a `git commit` command, runs pre-commit-secret-scan.sh and denies the command if it finds a
# secret or cannot run. A command that also stages (`git add`, `commit -a`/`--all`) is scanned with
# --with-worktree, because nothing is staged yet when this hook runs. Other commands pass.
# Found from any working directory: its path comes from CLAUDE_PROJECT_DIR in .claude/settings.json.
# Reads the hook JSON on stdin; prints a deny decision, or nothing to allow. Fails closed.
set -euo pipefail

scan="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/pre-commit-secret-scan.sh"
mode="$(python3 -c '
import json, re, sys
cmd = json.load(sys.stdin).get("tool_input", {}).get("command", "")
commit = re.search(r"(^|[\s;&|(])git(\s+-\S+(\s+[^-\s]\S*)?)*\s+commit(\s|$)", cmd)
staging = re.search(r"(^|[\s;&|(])git\s+add(\s|$)", cmd) or re.search(r"\bcommit\b[^;&|\n]*\s(-[a-zA-Z]*a[a-zA-Z]*|--all)(\s|$)", cmd)
print("worktree" if commit and staging else "staged" if commit else "none")
' 2> /dev/null || echo error)"

deny() {
  printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"%s"}}\n' "$1"
}

case "$mode" in
  none) exit 0 ;;
  staged) args=() ;;
  worktree) args=(--with-worktree) ;;
  *)
    deny "Secret scan could not read the command"
    exit 0
    ;;
esac
bash "$scan" "${args[@]}" > /dev/null 2>&1 || deny "Secret scan failed: run scripts/hooks/pre-commit-secret-scan.sh to see the finding"
