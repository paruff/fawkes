#!/usr/bin/env python3
"""Claude Code PreToolUse guard (Edit|Write) that keeps a subagent inside its write scope.

An agent may write only where `fawkes.writes` in `.agents/agents/<agent>.md` allows, and never
where its `fawkes.denies` (optional) matches: a deny wins over an allow. Claude
Code has no frontmatter field for write paths, so each agent declares this script as its
own hook (#3182, batch 4); OpenCode enforces the same list through its `edit` permissions.

Usage: agent-write-scope.py <agent>   (hook JSON on stdin)
Prints a deny decision on stdout, and nothing to allow. Fails closed: if the guard can't
decide, it denies and says why.
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

import yaml


class ScopeError(Exception):
    """The guard could not decide, so the write is denied."""


def load_contract(root: Path, agent: str) -> dict:
    path = root / ".agents" / "agents" / f"{agent}.md"
    if not path.is_file():
        raise ScopeError(f"no agent file for '{agent}' at {path}")
    match = re.match(r"^---\n(.*?)\n---", path.read_text(encoding="utf-8"), re.DOTALL)
    if not match:
        raise ScopeError(f"{path} has no YAML frontmatter")
    try:
        frontmatter = yaml.safe_load(match.group(1)) or {}
    except yaml.YAMLError as exc:
        raise ScopeError(f"{path} frontmatter is not valid YAML: {exc}") from exc
    contract = frontmatter.get("fawkes") if isinstance(frontmatter, dict) else None
    if not isinstance(contract, dict):
        raise ScopeError(f"{path} has no fawkes block")
    return contract


def load_writes(root: Path, agent: str) -> list[str]:
    writes = load_contract(root, agent).get("writes")
    if not isinstance(writes, list):
        raise ScopeError(f"{agent}: no fawkes.writes list in .agents/agents/{agent}.md")
    return [str(w) for w in writes]


def load_denies(root: Path, agent: str) -> list[str]:
    """Paths inside `writes` the agent still may not touch; absent means none."""
    denies = load_contract(root, agent).get("denies")
    if denies is None:
        return []
    if not isinstance(denies, list):
        raise ScopeError(f"{agent}: fawkes.denies must be a list in .agents/agents/{agent}.md")
    return [str(d) for d in denies]


def glob_regex(pattern: str) -> re.Pattern[str]:
    """`**` matches across directories, `*` and `?` stay inside one."""
    out: list[str] = []
    i = 0
    while i < len(pattern):
        if pattern.startswith("**", i):
            out.append(".*")
            i += 2
        elif pattern[i] == "*":
            out.append("[^/]*")
            i += 1
        elif pattern[i] == "?":
            out.append("[^/]")
            i += 1
        else:
            out.append(re.escape(pattern[i]))
            i += 1
    return re.compile("".join(out) + r"\Z")


def decide(root: Path, agent: str, file_path: str) -> str | None:
    """Return the reason to deny the write, or None to allow it."""
    writes = load_writes(root, agent)
    root_real = Path(os.path.realpath(root))
    target = Path(file_path)
    if not target.is_absolute():
        target = root_real / target
    real = Path(os.path.realpath(target))  # resolves '..' and symlinks before matching
    try:
        relative = real.relative_to(root_real).as_posix()
    except ValueError:
        return f"{agent} may not write {file_path}: it is outside the repository"
    if any(glob_regex(d).match(relative) for d in load_denies(root, agent)):
        return (
            f"{agent} may not write {relative}: its fawkes.denies covers it "
            f"(.agents/agents/{agent}.md). It needs the owner's approval (AGENTS.md §6): stop and ask."
        )
    if any(glob_regex(w).match(relative) for w in writes):
        return None
    allowed = ", ".join(writes) if writes else "nothing"
    return (
        f"{agent} may not write {relative}. Its fawkes.writes allows: {allowed} "
        f"(.agents/agents/{agent}.md). Ask the owner, or hand off to the agent that owns this path."
    )


def deny(reason: str) -> None:
    print(
        json.dumps(
            {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": reason,
                }
            }
        )
    )


def main(argv: list[str]) -> int:
    default_root = Path(__file__).resolve().parents[2]
    root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or default_root)
    try:
        if len(argv) != 2:
            raise ScopeError("usage: agent-write-scope.py <agent>")
        payload = json.load(sys.stdin)
        tool_input = payload.get("tool_input") if isinstance(payload, dict) else None
        if not isinstance(tool_input, dict):
            raise ScopeError("the hook input has no tool_input")
        file_path = tool_input.get("file_path") or tool_input.get("notebook_path")
        if not file_path:
            raise ScopeError("the tool input has no file_path")
        reason = decide(root, argv[1], str(file_path))
    except Exception as exc:  # fail closed: any failure denies, and says why
        deny(f"agent write-scope guard could not run ({type(exc).__name__}): {exc}")
        return 0
    if reason:
        deny(reason)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
