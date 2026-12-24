#!/usr/bin/env python3
"""Print the Skills-Used commit trailer from a Claude Code session transcript (#3060).

Usage: scripts/skills-used-trailer.py ~/.claude/projects/<project>/<session>.jsonl
Prints `Skills-Used: <skill>[, <skill>...]`, distinct names in sorted order, or
`Skills-Used: none`. Exits 1 with a message if the file isn't a readable transcript.

Only the model's own `Skill` calls in that one file count. A skill a person starts by typing
/name leaves no `Skill` call, and each subagent has a transcript of its own.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Iterable
from pathlib import Path


def skills_used(lines: Iterable[str]) -> list[str]:
    """Return the distinct skill names in a transcript's `Skill` tool calls, sorted."""
    skills: set[str] = set()
    is_transcript = False
    for line in lines:
        row = json.loads(line)
        if row["type"] != "assistant":
            continue
        is_transcript = True
        for block in row["message"]["content"]:
            if block["type"] == "tool_use" and block["name"] == "Skill":
                skills.add(block["input"]["skill"])
    if not is_transcript:
        raise ValueError("no assistant rows, so not a session transcript")
    return sorted(skills)


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    path = Path(argv[0])
    try:
        # Iterate the file: str.splitlines() would also split on U+2028 inside a JSON string.
        with path.open(encoding="utf-8") as transcript:
            skills = skills_used(transcript)
    except (OSError, ValueError, LookupError, TypeError) as error:
        print(f"skills-used-trailer: cannot read {path}: {type(error).__name__}: {error}", file=sys.stderr)
        return 1
    print(f"Skills-Used: {', '.join(skills) or 'none'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
