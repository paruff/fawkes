#!/usr/bin/env python3
"""Check agent and command frontmatter boundaries (#3182).

Rules: docs/ai-sdlc/agent-boundaries/plan.md. Agents live in .agents/agents/ and
are mounted into Claude Code and OpenCode by symlinks; commands live in
.agents/commands/. Exit 0 when clean, 1 when any rule fails.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Any

import yaml

# Each process command runs as one agent: step -> agent (plan.md, "Process commands").
PROCESS_STEPS = {
    "intent": "planner",
    "spec": "planner",
    "plan": "planner",
    "build": "builder",
    "verify": "verifier",
    "review": "verifier",
    "ship": "operator",
}
MODEL_TIERS = {"planning", "implementation", "review", "operations"}
# Agents defined in uFawkesAI's canonical OpenCode config, not in this repo.
SUITE_AGENTS = {"fast", "medium"}
MOUNTS = (".claude/agents", ".opencode/agents")
WRITE_TOOLS = {"Edit", "Write", "NotebookEdit"}
HOME_PATH = re.compile(r"(?<![\w.])/(Users|home)/[^\s/]+/")


def split_frontmatter(path: Path) -> tuple[dict[str, Any] | None, str, str]:
    """Return (frontmatter, body, error). Frontmatter is None when it can't be read."""
    text = path.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.DOTALL)
    if not match:
        return None, text, "no YAML frontmatter between --- lines"
    try:
        data = yaml.safe_load(match.group(1)) or {}
    except yaml.YAMLError as exc:
        return None, match.group(2), f"frontmatter is not valid YAML: {exc}"
    if not isinstance(data, dict):
        return None, match.group(2), "frontmatter is not a mapping"
    return data, match.group(2), ""


def as_list(value: Any) -> list[str]:
    """Claude Code accepts a comma-separated string or a YAML list."""
    if value is None:
        return []
    if isinstance(value, str):
        return [v.strip() for v in value.split(",") if v.strip()]
    return [str(v) for v in value]


def agent_names(root: Path) -> set[str]:
    return {p.stem for p in (root / ".agents" / "agents").glob("*.md")}


def skill_exists(root: Path, name: str) -> bool:
    skills = root / ".agents" / "skills"
    return any(skills.rglob(f"{name}/SKILL.md")) or any(skills.rglob(f"{name}/skill.md"))


def has_write_scope_hook(fm: dict[str, Any], agent: str) -> bool:
    """Claude Code has no write-path field, so each agent runs the guard as its own hook."""
    hooks = fm.get("hooks")
    entries = hooks.get("PreToolUse") if isinstance(hooks, dict) else None
    for entry in entries if isinstance(entries, list) else []:
        if not isinstance(entry, dict):
            continue
        matcher = str(entry.get("matcher", ""))
        commands = [str(h.get("command", "")) for h in entry.get("hooks") or [] if isinstance(h, dict)]
        if (
            "Edit" in matcher
            and "Write" in matcher
            and any(f'agent-write-scope.py" {agent}' in c or f"agent-write-scope.py {agent}" in c for c in commands)
        ):
            return True
    return False


def check_agent(path: Path, root: Path, names: set[str]) -> list[str]:
    where = str(path.relative_to(root))
    fm, _, err = split_frontmatter(path)
    if fm is None:
        return [f"{where}: {err}"]
    errors: list[str] = []

    if fm.get("name") != path.stem:
        errors.append(f"{where}: name must be '{path.stem}' (the file name), got {fm.get('name')!r}")
    if not fm.get("description"):
        errors.append(f"{where}: description is required")
    if "model" in fm:
        errors.append(
            f"{where}: remove 'model': OpenCode skips an agent whose model isn't provider/model; use fawkes.model_tier"
        )
    if fm.get("mode") not in {"primary", "subagent", "all"}:
        errors.append(f"{where}: mode must be primary, subagent or all")

    for skill in as_list(fm.get("skills")):
        if not skill_exists(root, skill):
            errors.append(f"{where}: skill '{skill}' not found under .agents/skills/")

    contract = fm.get("fawkes")
    if not isinstance(contract, dict):
        errors.append(f"{where}: the fawkes block (writes, hands_off_to, model_tier) is required")
        return errors

    writes = as_list(contract.get("writes"))
    tier = contract.get("model_tier")
    if tier not in MODEL_TIERS:
        errors.append(f"{where}: fawkes.model_tier must be one of {sorted(MODEL_TIERS)}, got {tier!r}")
    target = contract.get("hands_off_to")
    if target != "human" and target not in names:
        errors.append(f"{where}: fawkes.hands_off_to must name an agent in .agents/agents/ or 'human', got {target!r}")

    rules = fm.get("permissions") or []
    edit_rules = [r for r in rules if isinstance(r, dict) and r.get("action") == "edit"]
    if not edit_rules or edit_rules[0].get("resource") != "*" or edit_rules[0].get("effect") != "deny":
        errors.append(f"{where}: permissions must start with an edit * deny rule")
    allowed = sorted(r.get("resource") for r in edit_rules if r.get("effect") == "allow")
    if allowed != sorted(writes):
        errors.append(f"{where}: fawkes.writes {sorted(writes)} must equal the edit allow rules {allowed}")

    if not has_write_scope_hook(fm, path.stem):
        errors.append(
            f"{where}: needs a PreToolUse hook on Edit|Write that runs "
            f"scripts/hooks/agent-write-scope.py {path.stem}, so Claude Code enforces writes"
        )
    tools = set(as_list(fm.get("tools")))
    if not writes and tools & WRITE_TOOLS:
        errors.append(f"{where}: writes is empty, so tools must not include {sorted(tools & WRITE_TOOLS)} (Edit/Write)")
    return errors


def check_mounts(root: Path) -> list[str]:
    errors: list[str] = []
    target = (root / ".agents" / "agents").resolve()
    for mount in MOUNTS:
        link = root / mount
        if not link.is_symlink():
            errors.append(f"{mount}: must be a symlink to ../.agents/agents so the harness loads the agents")
        elif link.resolve() != target:
            errors.append(f"{mount}: points at {link.resolve()}, not .agents/agents")
    return errors


def check_command(path: Path, root: Path, names: set[str]) -> list[str]:
    where = str(path.relative_to(root))
    fm, body, err = split_frontmatter(path)
    if fm is None:
        return [f"{where}: {err}"]
    errors: list[str] = []
    if not fm.get("description"):
        errors.append(f"{where}: description is required")
    if "model" in fm:
        errors.append(f"{where}: remove 'model': Claude Code and OpenCode read it in different formats")
    agent = fm.get("agent")
    if agent is not None and agent not in names | SUITE_AGENTS:
        errors.append(
            f"{where}: agent '{agent}' is neither in .agents/agents/ nor a suite agent {sorted(SUITE_AGENTS)}"
        )
    for line_no, line in enumerate(body.splitlines(), start=1):
        if HOME_PATH.search(line):
            errors.append(f"{where}: body line {line_no} hardcodes an absolute path under /Users or /home")
    return errors


def check_repo(root: Path) -> list[str]:
    names = agent_names(root)
    errors = check_mounts(root)
    for path in sorted((root / ".agents" / "agents").glob("*.md")):
        errors += check_agent(path, root, names)
    commands = root / ".agents" / "commands"
    for path in sorted(commands.rglob("*.md")):
        errors += check_command(path, root, names)
    for step, agent in PROCESS_STEPS.items():
        path = commands / "sdlc" / f"{step}.md"
        if not path.is_file():
            errors.append(f".agents/commands/sdlc/{step}.md: process command missing")
            continue
        fm, _, _ = split_frontmatter(path)
        if fm is None:
            continue  # check_command already reported it
        where = f".agents/commands/sdlc/{step}.md"
        if fm.get("agent") != agent:
            errors.append(f"{where}: must run as agent '{agent}', got {fm.get('agent')!r}")
        if fm.get("context") != "fork":
            errors.append(f"{where}: needs 'context: fork' so Claude Code runs it as the agent")
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args(argv)
    errors = check_repo(args.root)
    for error in errors:
        print(f"FAIL {error}")
    print(f"{len(errors)} problem(s)" if errors else "OK: agents, mounts and commands pass")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
