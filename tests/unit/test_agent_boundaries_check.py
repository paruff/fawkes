"""Tests for scripts/check-agent-boundaries.py (#3182).

Each test builds a small repo in tmp_path and checks one rule from
docs/ai-sdlc/agent-boundaries/plan.md.
"""

import importlib.util
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("agent_boundaries", ROOT / "scripts/check-agent-boundaries.py")
assert _spec and _spec.loader
checker = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(checker)

VALID_BUILDER = """---
name: builder
description: "Implements a planned feature."
tools: Read, Grep, Edit, Write, Bash
skills:
  - lang-python
mode: subagent
permissions:
  - {action: edit, resource: "*", effect: deny}
  - {action: edit, resource: "services/**", effect: allow}
  - {action: edit, resource: "tests/**", effect: allow}
fawkes:
  writes: ["services/**", "tests/**"]
  hands_off_to: verifier
  model_tier: implementation
hooks:
  PreToolUse:
    - matcher: "Edit|Write"
      hooks:
        - type: command
          command: 'uv run --python 3.14 --no-project --with pyyaml python "${CLAUDE_PROJECT_DIR:-.}/scripts/hooks/agent-write-scope.py" builder'
---
Body.
"""

VALID_VERIFIER = """---
name: verifier
description: "Proves the work is correct."
tools: Read, Grep, Bash
mode: subagent
permissions:
  - {action: edit, resource: "*", effect: deny}
fawkes:
  writes: []
  hands_off_to: human
  model_tier: review
hooks:
  PreToolUse:
    - matcher: "Edit|Write"
      hooks:
        - type: command
          command: 'uv run --python 3.14 --no-project --with pyyaml python "${CLAUDE_PROJECT_DIR:-.}/scripts/hooks/agent-write-scope.py" verifier'
---
Body.
"""

VALID_COMMAND = """---
description: Run promtool tests
agent: fast
---
Run `promtool test rules` in tests/prometheus.
"""


def make_repo(tmp_path: Path, mounts: bool = True) -> Path:
    agents = tmp_path / ".agents" / "agents"
    agents.mkdir(parents=True)
    (agents / "builder.md").write_text(VALID_BUILDER)
    (agents / "verifier.md").write_text(VALID_VERIFIER)
    (agents / "planner.md").write_text(VALID_VERIFIER.replace("verifier", "planner"))
    (agents / "operator.md").write_text(VALID_VERIFIER.replace("verifier", "operator"))
    skill = tmp_path / ".agents" / "skills" / "lang-python"
    skill.mkdir(parents=True)
    (skill / "SKILL.md").write_text("---\nname: lang-python\n---\n")
    commands = tmp_path / ".agents" / "commands"
    commands.mkdir(parents=True)
    (commands / "promtool-test.md").write_text(VALID_COMMAND)
    if mounts:
        for harness in (".claude", ".opencode"):
            (tmp_path / harness).mkdir()
            (tmp_path / harness / "agents").symlink_to("../.agents/agents")
    return tmp_path


def agent_errors(repo: Path, name: str) -> list[str]:
    names = checker.agent_names(repo)
    return checker.check_agent(repo / ".agents" / "agents" / f"{name}.md", repo, names)


def rewrite(repo: Path, name: str, old: str, new: str) -> None:
    path = repo / ".agents" / "agents" / f"{name}.md"
    text = path.read_text()
    assert old in text, f"fixture does not contain {old!r}"
    path.write_text(text.replace(old, new))


# --- agents -----------------------------------------------------------------


def test_valid_agents_have_no_errors(tmp_path: Path) -> None:
    repo = make_repo(tmp_path)
    for name in ("builder", "verifier"):
        assert agent_errors(repo, name) == []


def test_model_key_is_rejected_because_opencode_skips_the_agent(tmp_path: Path) -> None:
    repo = make_repo(tmp_path)
    rewrite(repo, "builder", "mode: subagent\n", "mode: subagent\nmodel: opus\n")
    assert any("model" in e for e in agent_errors(repo, "builder"))


def test_missing_fawkes_block_is_rejected(tmp_path: Path) -> None:
    repo = make_repo(tmp_path)
    rewrite(repo, "verifier", "fawkes:\n  writes: []\n  hands_off_to: human\n  model_tier: review\n", "")
    assert any("fawkes" in e for e in agent_errors(repo, "verifier"))


def test_writes_must_match_the_edit_allow_rules(tmp_path: Path) -> None:
    repo = make_repo(tmp_path)
    rewrite(repo, "builder", 'writes: ["services/**", "tests/**"]', 'writes: ["services/**"]')
    assert any("writes" in e for e in agent_errors(repo, "builder"))


def test_permissions_must_start_by_denying_all_edits(tmp_path: Path) -> None:
    repo = make_repo(tmp_path)
    rewrite(repo, "builder", '  - {action: edit, resource: "*", effect: deny}\n', "")
    assert any("edit * deny" in e for e in agent_errors(repo, "builder"))


def test_agent_that_writes_nothing_must_not_have_edit_tools(tmp_path: Path) -> None:
    repo = make_repo(tmp_path)
    rewrite(repo, "verifier", "tools: Read, Grep, Bash", "tools: Read, Grep, Bash, Edit")
    assert any("Edit" in e for e in agent_errors(repo, "verifier"))


def test_hands_off_to_must_name_an_agent_or_human(tmp_path: Path) -> None:
    repo = make_repo(tmp_path)
    rewrite(repo, "builder", "hands_off_to: verifier", "hands_off_to: reviewer")
    assert any("hands_off_to" in e for e in agent_errors(repo, "builder"))


def test_model_tier_must_be_a_known_tier(tmp_path: Path) -> None:
    repo = make_repo(tmp_path)
    rewrite(repo, "builder", "model_tier: implementation", "model_tier: opus")
    assert any("model_tier" in e for e in agent_errors(repo, "builder"))


def test_skills_must_exist(tmp_path: Path) -> None:
    repo = make_repo(tmp_path)
    rewrite(repo, "builder", "  - lang-python\n", "  - lang-cobol\n")
    assert any("lang-cobol" in e for e in agent_errors(repo, "builder"))


def test_agent_must_declare_the_write_scope_hook(tmp_path: Path) -> None:
    repo = make_repo(tmp_path)
    path = repo / ".agents" / "agents" / "builder.md"
    path.write_text(path.read_text().split("hooks:\n")[0] + "---\nBody.\n")
    assert any("agent-write-scope.py builder" in e for e in agent_errors(repo, "builder"))


def test_the_write_scope_hook_must_name_its_own_agent(tmp_path: Path) -> None:
    repo = make_repo(tmp_path)
    rewrite(repo, "builder", 'agent-write-scope.py" builder', 'agent-write-scope.py" verifier')
    assert any("agent-write-scope.py builder" in e for e in agent_errors(repo, "builder"))


def test_the_write_scope_hook_must_cover_edit_and_write(tmp_path: Path) -> None:
    repo = make_repo(tmp_path)
    rewrite(repo, "builder", 'matcher: "Edit|Write"', 'matcher: "Bash"')
    assert any("Edit|Write" in e for e in agent_errors(repo, "builder"))


def test_name_must_match_the_file_name(tmp_path: Path) -> None:
    repo = make_repo(tmp_path)
    rewrite(repo, "builder", "name: builder", "name: build")
    assert any("name" in e for e in agent_errors(repo, "builder"))


# --- mounts -----------------------------------------------------------------


def test_missing_harness_mounts_are_reported(tmp_path: Path) -> None:
    repo = make_repo(tmp_path, mounts=False)
    errors = checker.check_mounts(repo)
    assert any(".claude/agents" in e for e in errors)
    assert any(".opencode/agents" in e for e in errors)


def test_symlinked_mounts_pass(tmp_path: Path) -> None:
    assert checker.check_mounts(make_repo(tmp_path)) == []


def test_a_real_directory_is_not_a_mount(tmp_path: Path) -> None:
    repo = make_repo(tmp_path)
    (repo / ".claude" / "agents").unlink()
    (repo / ".claude" / "agents").mkdir()
    assert any(".claude/agents" in e for e in checker.check_mounts(repo))


# --- commands ---------------------------------------------------------------


def command_errors(repo: Path, body: str, name: str = "c.md") -> list[str]:
    path = repo / ".agents" / "commands" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)
    return checker.check_command(path, repo, checker.agent_names(repo))


def test_valid_command_has_no_errors(tmp_path: Path) -> None:
    repo = make_repo(tmp_path)
    assert command_errors(repo, VALID_COMMAND) == []


@pytest.mark.parametrize(
    ("old", "new", "expected"),
    [
        ("description: Run promtool tests\n", "", "description"),  # required
        ("agent: fast\n", "agent: fast\nmodel: sonnet\n", "model"),  # formats clash
        ("agent: fast", "agent: slow", "slow"),  # unknown agent
    ],
)
def test_command_frontmatter_rules(tmp_path: Path, old: str, new: str, expected: str) -> None:
    repo = make_repo(tmp_path)
    assert any(expected in e for e in command_errors(repo, VALID_COMMAND.replace(old, new)))


@pytest.mark.parametrize("path", ["/Users/someone/repo/tests", "/home/ci/work/tests"])
def test_command_must_not_hardcode_a_home_path(tmp_path: Path, path: str) -> None:
    repo = make_repo(tmp_path)
    body = VALID_COMMAND.replace("tests/prometheus", path)
    assert any("absolute path" in e for e in command_errors(repo, body))


# --- whole repo -------------------------------------------------------------


def test_missing_process_commands_are_reported(tmp_path: Path) -> None:
    repo = make_repo(tmp_path)
    errors = checker.check_repo(repo)
    for step in checker.PROCESS_STEPS:
        assert any(f"sdlc/{step}.md" in e for e in errors)


def write_process_commands(repo: Path, agent_for: dict[str, str] | None = None) -> None:
    for step, agent in (agent_for or checker.PROCESS_STEPS).items():
        body = f"---\ndescription: step\ncontext: fork\nagent: {agent}\n---\nDo $ARGUMENTS.\n"
        command_errors(repo, body, f"sdlc/{step}.md")


def test_complete_repo_passes(tmp_path: Path) -> None:
    repo = make_repo(tmp_path)
    write_process_commands(repo)
    assert checker.check_repo(repo) == []
    assert checker.main(["--root", str(repo)]) == 0


def test_process_command_must_run_as_its_planned_agent(tmp_path: Path) -> None:
    repo = make_repo(tmp_path)
    write_process_commands(repo, {**checker.PROCESS_STEPS, "ship": "builder"})
    assert any("sdlc/ship.md" in e and "operator" in e for e in checker.check_repo(repo))


def test_process_command_must_fork_so_claude_code_uses_the_agent(tmp_path: Path) -> None:
    repo = make_repo(tmp_path)
    write_process_commands(repo)
    path = repo / ".agents" / "commands" / "sdlc" / "plan.md"
    path.write_text(path.read_text().replace("context: fork\n", ""))
    assert any("sdlc/plan.md" in e and "context: fork" in e for e in checker.check_repo(repo))


def test_main_fails_when_there_are_errors(tmp_path: Path) -> None:
    repo = make_repo(tmp_path, mounts=False)
    assert checker.main(["--root", str(repo)]) == 1


# --- the real repository ------------------------------------------------------


def test_the_repos_own_agents_and_mounts_pass() -> None:
    names = checker.agent_names(ROOT)
    assert names == {"planner", "builder", "verifier", "operator"}
    errors = checker.check_mounts(ROOT)
    for name in sorted(names):
        errors += checker.check_agent(ROOT / ".agents" / "agents" / f"{name}.md", ROOT, names)
    assert errors == []


@pytest.mark.parametrize("mount", checker.MOUNTS)
def test_the_mounts_are_not_gitignored(mount: str) -> None:
    """A fresh clone must get the mounts, so git must be able to track them."""
    ignored = subprocess.run(["git", "check-ignore", "-q", mount], cwd=ROOT, check=False)
    assert ignored.returncode == 1, f"{mount} is gitignored: a fresh clone would not have it"


def test_the_whole_repo_passes() -> None:
    assert checker.check_repo(ROOT) == []
