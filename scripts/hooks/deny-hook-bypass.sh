#!/usr/bin/env bash
# deny-hook-bypass.sh: Claude Code PreToolUse (Bash) guard. Denies commands that skip git hooks, so
# the agent fixes the failing hook instead. The git hooks do the checking and CI is the authority;
# this closes the agent-side bypass. Quoted strings and heredoc bodies are data, not flags.
#
# Denied: --no-verify, `git commit -n`, SKIP= / LEFTHOOK= / HUSKY= env vars, core.hooksPath.
# Reads the hook JSON on stdin; prints a deny decision, or nothing to allow. Always exits 0.
set -euo pipefail

python3 -c '
import json, re, sys

cmd = json.load(sys.stdin).get("tool_input", {}).get("command", "")
text = re.sub(r"<<-?\s*[\x27\"]?(\w+)[\x27\"]?[^\n]*\n.*?\n\1\b", "", cmd, flags=re.S)  # heredoc bodies
text = re.sub(r"\"(?:\\.|[^\"\\])*\"|\x27[^\x27]*\x27", "", text)  # quoted strings
rules = [
    (r"\bgit\b[^|;&\n]*--no-verify\b", "--no-verify"),
    (r"\bgit\s+commit\b[^|;&\n]*\s-[a-zA-Z]*n[a-zA-Z]*(\s|$)", "git commit -n"),
    (r"(^|[\s;&|])(SKIP|LEFTHOOK|HUSKY|PRE_COMMIT_ALLOW_NO_CONFIG)=", "a hook-skip environment variable"),
    (r"core\.hooksPath", "core.hooksPath"),
]
for pattern, what in rules:
    if re.search(pattern, text):
        reason = (
            f"Blocked: {what} skips git hooks. Fix the failing hook instead; never bypass it, and never "
            "weaken a hook or a test. scripts/shift-left.sh shift-left-triage says which failures are yours."
        )
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                                 "permissionDecision": "deny",
                                                 "permissionDecisionReason": reason}}))
        break
'
