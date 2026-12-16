#!/usr/bin/env python3
"""Print the review tier (low, medium or high) for a diff (#3183).

The tiers come from REVIEW.md, "Risk sets the depth". The highest tier of any changed
path wins; a path no rule names is medium, never low.

Input: `git diff --name-status` lines (`M<TAB>path`) or bare paths, on stdin or as files
named by arguments. Usage: git diff --name-status origin/main... | scripts/review-tier.py
"""

from __future__ import annotations

import fnmatch
import sys
from pathlib import Path

# CODEOWNERS patterns for the High tier. The test checks each has an @paruff line.
CODEOWNERS_HIGH_PATHS: list[str] = [
    "/infra/",
    "/.github/workflows/",
    "/.github/CODEOWNERS",
    "/AGENTS.md",
    "/platform/apps/openbao/",
    "/platform/apps/openbao-secrets/",
    "/platform/apps/external-secrets/",
    "/platform/apps/sealed-secrets/",
    "/platform/apps/kyverno/",
    "/platform/policies/",
    "/platform/apps/argocd/",
    "*-application.yaml",
    "*rbac*",
    "**/secrets/",
]

# fnmatch patterns for the same set; `*` crosses `/` here, which is what we want.
HIGH = [
    "infra/*",
    ".github/workflows/*",
    ".github/CODEOWNERS",
    "AGENTS.md",
    "platform/apps/openbao/*",
    "platform/apps/openbao-secrets/*",
    "platform/apps/external-secrets/*",
    "platform/apps/sealed-secrets/*",
    "platform/apps/kyverno/*",
    "platform/policies/*",
    "platform/apps/argocd/*",
    "*-application.yaml",
    "*rbac*",
    "*rolebinding*",
    "*/secrets/*",
]
MEDIUM = ["services/*", "scripts/*", "templates/*", "charts/*", "platform/*"]
LOW = ["docs/*", "design-system/*"]
ORDER = {"low": 0, "medium": 1, "high": 2}


def _match(path: str, patterns: list[str]) -> bool:
    return any(fnmatch.fnmatchcase(path, p) for p in patterns)


def parse_changes(text: str) -> list[tuple[str, str]]:
    """Parse name-status lines or bare paths into (status letter, path); renames use the new path."""
    changes: list[tuple[str, str]] = []
    for line in text.splitlines():
        if not line.strip():
            continue
        parts = line.split("\t")
        if len(parts) == 1:
            changes.append(("M", parts[0].strip()))
        else:
            changes.append((parts[0][0], parts[-1].strip()))
    return changes


def tier_of_path(status: str, path: str) -> str:
    """Return the tier one changed path puts the PR in."""
    if _match(path, HIGH):
        return "high"
    if _match(path, LOW):
        return "low"
    if path.startswith("tests/") and status == "A":
        return "low"
    return "medium"


def tier_of(changes: list[tuple[str, str]]) -> str:
    """Return the highest tier across all changes; an empty diff is low."""
    result = "low"
    for status, path in changes:
        t = tier_of_path(status, path)
        if ORDER[t] > ORDER[result]:
            result = t
    return result


def main(argv: list[str]) -> int:
    text = "".join(Path(f).read_text(encoding="utf-8") for f in argv) if argv else sys.stdin.read()
    print(tier_of(parse_changes(text)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
