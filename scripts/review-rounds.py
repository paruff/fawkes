#!/usr/bin/env python3
"""Say which review round to run on a PR, and from which commit (#3183).

Each agent review ends with `<!-- fawkes-review round=N head=SHA -->`. Round 1 reviews
the whole PR. Rounds 2 and 3 review only the commits after the previous round's head.
Round 4 is refused (exit 2): ask the author to reconsider the approach (REVIEW.md, "Rounds").

Usage: scripts/review-rounds.py <PR number> | --comments-file comments.json
Prints {"round": N, "since": SHA|null, "stop": bool}.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

MAX_ROUNDS = 3
MARKER = re.compile(r"<!--\s*fawkes-review\s+round=(\d+)\s+head=([0-9a-fA-F]+)\s*-->")


def plan(bodies: list[str]) -> dict[str, object]:
    """Return the round to run and the commit to review since, from comment bodies."""
    seen: dict[int, str] = {}
    for body in bodies:
        for n, sha in MARKER.findall(body):
            seen[int(n)] = sha
    if not seen:
        return {"round": 1, "since": None, "stop": False}
    last = max(seen)
    return {"round": last + 1, "since": seen[last], "stop": last + 1 > MAX_ROUNDS}


def pr_bodies(pr: str) -> list[str]:
    """Fetch comment and review bodies for a PR with gh."""
    out = subprocess.run(
        ["gh", "pr", "view", pr, "--json", "comments,reviews"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    data = json.loads(out)
    return [c["body"] for c in data["comments"]] + [r["body"] for r in data["reviews"]]


def main(argv: list[str]) -> int:
    if len(argv) == 2 and argv[0] == "--comments-file":
        bodies = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
    elif len(argv) == 1:
        bodies = pr_bodies(argv[0])
    else:
        print(__doc__, file=sys.stderr)
        return 1
    result = plan(bodies)
    print(json.dumps(result))
    if result["stop"]:
        print(
            f"Round {result['round']} refused: {MAX_ROUNDS} rounds are done. Ask the author "
            "to reconsider the approach instead of posting another review.",
            file=sys.stderr,
        )
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
