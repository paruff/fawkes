"""Check skill-router data is self-consistent (no LLM; pure data checks).

Run from the repo root:  python .agents/skills/_lint/check_router.py
Exit 1 on any inconsistency.
"""

import sys
from pathlib import Path

import yaml

ROUTER = Path(".agents/skills/skill-router")
SKILLS = Path(".agents/skills")


def load(path: Path) -> dict:
    return yaml.safe_load(path.read_text())


def skill_names(root: Path) -> set[str]:
    """Directory name and frontmatter `name` of every SKILL.md."""
    names: set[str] = set()
    for p in root.rglob("SKILL.md"):
        names.add(p.parent.name)
        text = p.read_text()
        if text.startswith("---\n"):
            fm = yaml.safe_load(text.split("---\n", 2)[1]) or {}
            if isinstance(fm, dict) and fm.get("name"):
                names.add(str(fm["name"]))
    return names


def check(routing: dict, cases: list[dict], skill_dirs: set[str]) -> list[str]:
    errors: list[str] = []
    skills = {s["name"]: s for s in routing["skills"]}
    seen: set[str] = set()
    for s in routing["skills"]:
        if s["name"] in seen:
            errors.append(f"duplicate router entry '{s['name']}'")
        seen.add(s["name"])
    # Collapsed children stay routable as aliases of the parent that subsumes them.
    aliases = {c for s in skills.values() for c in s.get("subsumes", [])}
    for name in skills:
        if name not in skill_dirs and name not in aliases:
            errors.append(f"router lists '{name}': no SKILL.md and no parent subsumes it")
    for a in routing.get("ambiguities", []):
        pair = a["pair"]
        if a["prefer"] not in pair:
            errors.append(f"ambiguity {pair}: prefer '{a['prefer']}' is not in the pair")
        for n in pair:
            if n not in skills:
                errors.append(f"ambiguity {pair}: '{n}' is not a routed skill")
    for c in cases:
        exp = c["expected_skill"]
        if exp != "NO_SKILL" and exp not in skills:
            errors.append(f"case {c['id']}: expected_skill '{exp}' is not a routed skill")
            continue
        handles = skills[exp]["handles"] if exp != "NO_SKILL" else []
        for p in c.get("matched_phrases", []):
            # cases may quote a fragment of a longer handle phrase
            if not any(p in h for h in handles):
                errors.append(f"case {c['id']}: phrase '{p}' is not in '{exp}' handles")
    return errors


def main() -> int:
    routing = load(ROUTER / "routing.yaml")
    cases = load(ROUTER / "tests" / "routing_cases.yaml")["test_cases"]
    dirs = skill_names(SKILLS)
    errors = check(routing, cases, dirs)
    for e in errors:
        print(f"FAIL: {e}")
    print(f"{len(routing['skills'])} skills, {len(cases)} cases, {len(errors)} problems")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
