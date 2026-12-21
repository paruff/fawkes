"""The project's Claude Code allowlist stays read-only: a prompt skipped is a prompt that cannot stop a write."""

import json
import re
from pathlib import Path

SETTINGS = Path(__file__).resolve().parents[2] / ".claude" / "settings.json"
MUTATING = re.compile(
    r"\b(apply|delete|patch|replace|edit|create|scale|rollout|exec|cp|drain|cordon|taint|annotate|label"
    r"|install|upgrade|uninstall|rollback|sync|push|merge|rebase|reset|checkout|commit|clean|stash|close|comment"
    r"|edit|rm|put|write|destroy|import)\b"
)


def _allow() -> list[str]:
    return json.loads(SETTINGS.read_text()).get("permissions", {}).get("allow", [])


def test_the_project_allows_some_read_only_commands() -> None:
    allow = _allow()
    assert "Bash(kubectl get:*)" in allow
    assert "Bash(gh pr view:*)" in allow


def test_every_allowed_command_is_a_bash_prefix_rule() -> None:
    for rule in _allow():
        assert re.fullmatch(r"Bash\([a-z][a-z0-9./ -]*:\*\)", rule), f"not a plain prefix rule: {rule}"


def test_no_allowed_command_can_write() -> None:
    for rule in _allow():
        assert not MUTATING.search(rule), f"allowlist must be read-only, found: {rule}"


def test_nothing_is_allowed_for_a_shell_or_an_interpreter() -> None:
    for rule in _allow():
        assert not re.match(r"Bash\((bash|sh|zsh|python3?|node|env|sudo|xargs|eval)\b", rule), rule


def test_the_existing_hooks_are_kept() -> None:
    hooks = json.loads(SETTINGS.read_text())["hooks"]
    assert {"PreToolUse", "PostToolUse", "SessionStart", "Stop"} <= set(hooks)
