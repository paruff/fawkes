"""The agent cannot bypass git hooks: --no-verify and friends are denied at tool time (#2354).

Layer 1 of three: this PreToolUse guard stops the agent, the git hooks enforce locally, and CI is the
authority. Quoted text and heredoc bodies are data (a commit message may mention --no-verify).
"""

import json
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts/hooks/deny-hook-bypass.sh"


def decision(command: str) -> str:
    payload = json.dumps({"tool_name": "Bash", "tool_input": {"command": command}})
    r = subprocess.run(["bash", str(SCRIPT)], input=payload, capture_output=True, text=True, check=False)
    assert r.returncode == 0, r.stderr
    if not r.stdout.strip():
        return "allow"
    return json.loads(r.stdout)["hookSpecificOutput"]["permissionDecision"]


@pytest.mark.parametrize(
    "command",
    [
        "git commit --no-verify -m x",
        "git push origin main --no-verify",
        "git commit -nm x",
        "git commit -n -m x",
        "SKIP=ruff git commit -m x",
        "LEFTHOOK=0 git push",
        "git -c core.hooksPath=/dev/null commit -m x",
        "git config core.hooksPath /dev/null",
    ],
)
def test_bypasses_are_denied(command: str) -> None:
    assert decision(command) == "deny"


@pytest.mark.parametrize(
    "command",
    [
        "git status",
        "git commit -m 'fix: never use --no-verify'",
        'git commit -m "docs: SKIP= is not allowed"',
        "git commit --amend -m x",
        "git push -n origin main",
        "git commit -q -m \"$(cat <<'EOF'\nfix: do not bypass with --no-verify\n\nbody\nEOF\n)\"",
        "gh pr create --title t --body 'mentions --no-verify'",
    ],
)
def test_ordinary_commands_pass(command: str) -> None:
    assert decision(command) == "allow"


def test_the_guard_is_wired_into_the_bash_pretooluse_hook() -> None:
    settings = json.loads((ROOT / ".claude/settings.json").read_text())
    bash = [g for g in settings["hooks"]["PreToolUse"] if g.get("matcher") == "Bash"]
    commands = [h["command"] for g in bash for h in g["hooks"]]
    assert any("deny-hook-bypass.sh" in c for c in commands)
