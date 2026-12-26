#!/usr/bin/env python3
"""
Skill Lint Checker

Validates all SKILL.md files against the canonical schema.
Exits with 0 if only allowlisted skills fail (warn mode).
Exits with 1 if a new skill fails OR an allowlisted skill was removed.
"""

from __future__ import annotations

import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

import yaml

SKILLS_DIR = Path(".agents/skills")
ALLOWLIST_FILE = SKILLS_DIR / "_lint" / "allowlist.txt"

# Regex for secret detection
SECRET_REGEX = re.compile(r'(?i)(password|token|secret|api[_-]?key)\s*[:=]\s*[\'"]?[^\'"]+[\'"]?', re.IGNORECASE)
# Examples are not secrets: fenced blocks, and values that are a GitHub `${{ secrets.X }}` reference, the safe
# pattern the workflow skills teach (#2741 question 1, owner's pick).
FENCE_REGEX = re.compile(r"```.*?```", re.DOTALL)
SECRETS_REFERENCE = re.compile(r"\$\{\{\s*secrets\.")


def secret_findings(body: str) -> list[str]:
    """Secret-like assignments outside fenced blocks whose value isn't a `${{ secrets.X }}` reference."""
    found = []
    for match in SECRET_REGEX.finditer(FENCE_REGEX.sub("", body)):
        value = re.split(r"[:=]", match.group(0), maxsplit=1)[1].lstrip().lstrip("'\"")
        if not SECRETS_REFERENCE.match(value):
            found.append(match.group(0))
    return found


# Regex for unpinned pip install
PIP_INSTALL_REGEX = re.compile(r"pip install\s+([^\n`]+)", re.IGNORECASE)


@dataclass
class LintResult:
    skill_name: str
    path: str
    errors: list[str]
    warnings: list[str]
    is_allowlisted: bool
    passed: bool  # True if no errors (or only warnings on allowlisted)


def load_allowlist() -> set[str]:
    """Load allowlist from file. Returns empty set if file missing."""
    if not ALLOWLIST_FILE.exists():
        return set()
    with open(ALLOWLIST_FILE) as f:
        return {line.strip() for line in f if line.strip() and not line.startswith("#")}


def find_skill_files() -> list[Path]:
    """Find all SKILL.md / skill.md files."""
    return list(SKILLS_DIR.rglob("SKILL.md")) + list(SKILLS_DIR.rglob("skill.md"))


def parse_skill_file(path: Path) -> tuple[dict | None, str]:
    """Parse SKILL.md file, return (frontmatter, body) or (None, raw)."""
    try:
        with open(path, "r") as f:
            content = f.read()
    except Exception as e:
        return None, f"Failed to read file: {e}"

    # Extract frontmatter
    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            try:
                fm = yaml.safe_load(parts[1])
                body = parts[2] if len(parts) > 2 else ""
                return fm, body
            except yaml.YAMLError as e:
                return None, f"YAML parse error: {e}"
    return None, content


def validate_frontmatter(fm: dict | None, path: Path) -> list[str]:
    """Validate frontmatter against schema. Returns list of errors."""
    errors = []
    if fm is None:
        errors.append("Missing or invalid frontmatter (no valid YAML between ---)")
        return errors

    # Required fields
    required_fields = ["name", "description", "when_to_use", "when_not_to_use", "inputs", "outputs", "escalation"]
    for field in required_fields:
        if field not in fm:
            errors.append(f"Missing required frontmatter field: {field}")

    # name: kebab-case, matches directory name
    if "name" in fm:
        name = fm["name"]
        if not isinstance(name, str):
            errors.append("'name' must be a string")
        elif not re.match(r"^[a-z0-9]+(-[a-z0-9]+)*$", name):
            errors.append("'name' must be kebab-case (lowercase, hyphens only)")
        # Check directory name match
        dir_name = path.parent.name
        if name != dir_name:
            errors.append(f"'name' ({name}) does not match directory name ({dir_name})")

    # description: string, ≤ 160 chars, one sentence
    if "description" in fm:
        desc = fm["description"]
        if not isinstance(desc, str):
            errors.append("'description' must be a string")
        elif len(desc) > 160:
            errors.append(f"'description' exceeds 160 characters ({len(desc)})")
        elif desc.count(".") > 1:
            errors.append("'description' should be one sentence")

    # when_to_use: list of >= 1 trigger phrase
    if "when_to_use" in fm:
        wtu = fm["when_to_use"]
        if not isinstance(wtu, list):
            errors.append("'when_to_use' must be a list")
        elif len(wtu) < 1:
            errors.append("'when_to_use' must have at least 1 trigger phrase")
        else:
            for i, item in enumerate(wtu):
                if not isinstance(item, str):
                    errors.append(f"'when_to_use[{i}]' must be a string")

    # when_not_to_use: list of >= 1 exclusion phrase
    if "when_not_to_use" in fm:
        wntu = fm["when_not_to_use"]
        if not isinstance(wntu, list):
            errors.append("'when_not_to_use' must be a list")
        elif len(wntu) < 1:
            errors.append("'when_not_to_use' must have at least 1 exclusion phrase")
        else:
            for i, item in enumerate(wntu):
                if not isinstance(item, str):
                    errors.append(f"'when_not_to_use[{i}]' must be a string")

    # inputs: object or list (typed fields, not free text)
    if "inputs" in fm:
        inputs = fm["inputs"]
        if not isinstance(inputs, (dict, list)):
            errors.append("'inputs' must be an object (dict) or list")
        # If dict, check values are typed (not just strings)
        if isinstance(inputs, dict):
            for k, v in inputs.items():
                if isinstance(v, str) and v.strip() == "":
                    errors.append(f"input '{k}' has empty string value (should be typed)")

    # outputs: object or list (typed fields)
    if "outputs" in fm:
        outputs = fm["outputs"]
        if not isinstance(outputs, (dict, list)):
            errors.append("'outputs' must be an object (dict) or list")

    # escalation: string
    if "escalation" in fm:
        esc = fm["escalation"]
        if not isinstance(esc, str):
            errors.append("'escalation' must be a string")

    return errors


def validate_body(body: str, fm: dict | None, path: Path) -> list[str]:
    """Validate body against schema. Returns list of errors."""
    errors = []

    if not body or not body.strip():
        errors.append("Body is empty")
        return errors

    # Check for process section with numbered steps (>=2)
    # Blank fenced code so a "# comment" or "1." inside it can't end or fill the section.
    prose = re.sub(r"```.*?```", lambda m: "\n" * m.group(0).count("\n"), body, flags=re.DOTALL)
    process_match = re.search(r"##?\s*process:?\s*\n(.*?)(?=\n## |\n# |\Z)", prose, re.IGNORECASE | re.DOTALL)
    if not process_match:
        errors.append("Missing 'process:' section with numbered steps")
    else:
        process_content = process_match.group(1)
        # Count numbered steps (1., 2., etc. or 1) 2) etc.)
        steps = re.findall(r"^\s*\d+[\.\)]\s", process_content, re.MULTILINE)
        if len(steps) < 2:
            errors.append(f"'process:' section must have at least 2 numbered steps (found {len(steps)})")

    # Line count <= 500
    line_count = len(body.splitlines())
    if line_count > 500:
        errors.append(f"Skill exceeds 500 lines ({line_count})")

    # No secrets
    secret_matches = secret_findings(body)
    if secret_matches:
        errors.append(f"Potential secret found in body: {secret_matches[:3]}...")

    # No unpinned pip install
    pip_matches = PIP_INSTALL_REGEX.findall(body)
    for match in pip_matches:
        # -e/-r install a local path or a requirements file, which carries its own pins
        if not match.startswith(("-e", "-r")) and "==" not in match:
            errors.append(f"Unpinned pip install found: 'pip install {match.strip()}' (should use ==)")

    return errors


def check_skill(path: Path, allowlist: set[str]) -> LintResult:
    """Check a single skill file."""
    skill_name = path.parent.name
    is_allowlisted = skill_name in allowlist

    fm, body = parse_skill_file(path)

    fm_errors = validate_frontmatter(fm, path)
    body_errors = validate_body(body, fm, path)

    all_errors = fm_errors + body_errors
    passed = len(all_errors) == 0

    return LintResult(
        skill_name=skill_name,
        path=str(path),
        errors=all_errors,
        warnings=[],  # We'll collect warnings separately if needed
        is_allowlisted=is_allowlisted,
        passed=passed,
    )


def main():
    allowlist = load_allowlist()
    skill_files = find_skill_files()

    results = []
    for path in skill_files:
        # Skip the lint/checker itself and template/creator
        if (
            "_lint" in path.parts
            or "_template" in path.parts
            or "skill-creator" in path.parts
            or "skill-router" in path.parts
        ):
            continue
        results.append(check_skill(path, allowlist))

    # Print summary
    total = len(results)
    passed = sum(1 for r in results if r.passed)
    failed_new = sum(1 for r in results if not r.passed and not r.is_allowlisted)
    warn_allowlisted = sum(1 for r in results if not r.passed and r.is_allowlisted)

    print(f"\n=== Skill Lint Summary ===")
    print(f"Total skills checked: {total}")
    print(f"Passed: {passed}")
    print(f"WARN (allowlisted): {warn_allowlisted}")
    print(f"FAIL (new): {failed_new}")

    # Print details for failures
    for r in results:
        if not r.passed:
            status = "WARN" if r.is_allowlisted else "FAIL"
            print(f"\n  {status}: {r.skill_name} ({r.path})")
            for err in r.errors:
                print(f"    - {err}")

    # Check if any allowlisted skill is missing
    existing_skills = {r.skill_name for r in results}
    missing_from_allowlist = allowlist - existing_skills
    if missing_from_allowlist:
        print(f"\nERROR: Allowlist contains removed skills: {missing_from_allowlist}")
        print("       Remove them from allowlist.txt")
        sys.exit(1)

    # Exit code logic:
    # - 0 if only allowlisted skills fail (warn mode)
    # - 1 if any new skill fails OR removed skill still in allowlist
    if failed_new > 0:
        print(f"\nFAIL: {failed_new} new skill(s) failed validation")
        sys.exit(1)
    else:
        print(f"\nOK: All new skills pass. {warn_allowlisted} allowlisted skills have warnings.")
        sys.exit(0)


if __name__ == "__main__":
    main()
