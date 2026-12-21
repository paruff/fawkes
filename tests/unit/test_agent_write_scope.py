"""Tests for scripts/hooks/agent-write-scope.py (#3182, batch 4).

The hook runs as a Claude Code PreToolUse guard on Edit and Write inside each agent.
It must allow only paths in that agent's fawkes.writes, and fail closed on any error.
"""

import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts/hooks/agent-write-scope.py"
_spec = importlib.util.spec_from_file_location("agent_write_scope", SCRIPT)
assert _spec and _spec.loader
scope = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(scope)

AGENT = """---
name: builder
description: "x"
fawkes:
  writes: ["services/**", "scripts/*.py", "docs/ai-sdlc/**"]
---
Body.
"""
NOTHING = AGENT.replace("name: builder", "name: verifier").replace(
    'writes: ["services/**", "scripts/*.py", "docs/ai-sdlc/**"]', "writes: []"
)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    agents = tmp_path / ".agents" / "agents"
    agents.mkdir(parents=True)
    (agents / "builder.md").write_text(AGENT)
    (agents / "verifier.md").write_text(NOTHING)
    (tmp_path / ".github" / "workflows").mkdir(parents=True)
    (tmp_path / "services").mkdir()
    return tmp_path


def test_a_path_inside_writes_is_allowed(repo: Path) -> None:
    assert scope.decide(repo, "builder", str(repo / "services/api/main.py")) is None


def test_a_relative_path_is_read_from_the_repo_root(repo: Path) -> None:
    assert scope.decide(repo, "builder", "docs/ai-sdlc/x/plan.md") is None


def test_a_path_outside_writes_is_denied(repo: Path) -> None:
    reason = scope.decide(repo, "builder", ".github/workflows/ci.yml")
    assert reason and "builder" in reason and ".github/workflows/ci.yml" in reason


def test_dot_dot_cannot_climb_out_of_a_scope(repo: Path) -> None:
    assert scope.decide(repo, "builder", "services/../.github/workflows/ci.yml")


def test_a_symlink_cannot_point_a_scope_at_another_directory(repo: Path) -> None:
    (repo / "services" / "sneaky").symlink_to(repo / ".github")
    assert scope.decide(repo, "builder", "services/sneaky/workflows/ci.yml")


def test_a_path_outside_the_repo_is_denied(repo: Path) -> None:
    assert scope.decide(repo, "builder", "/etc/hosts")


def test_one_star_does_not_cross_a_directory(repo: Path) -> None:
    assert scope.decide(repo, "builder", "scripts/check.py") is None
    assert scope.decide(repo, "builder", "scripts/sub/check.py")


def test_an_agent_that_writes_nothing_is_denied_everywhere(repo: Path) -> None:
    assert scope.decide(repo, "verifier", "docs/ai-sdlc/x/plan.md")


def test_an_unknown_agent_is_an_error_not_an_allow(repo: Path) -> None:
    with pytest.raises(scope.ScopeError, match="ghost"):
        scope.load_writes(repo, "ghost")


def run_hook(repo: Path, agent: str, payload: str) -> subprocess.CompletedProcess[str]:
    env = {**os.environ, "CLAUDE_PROJECT_DIR": str(repo)}
    return subprocess.run(
        [sys.executable, str(SCRIPT), agent], input=payload, text=True, capture_output=True, env=env, check=False
    )


def decision(result: subprocess.CompletedProcess[str]) -> dict:
    return json.loads(result.stdout)["hookSpecificOutput"] if result.stdout.strip() else {}


def test_the_hook_prints_nothing_to_allow(repo: Path) -> None:
    payload = json.dumps({"tool_name": "Write", "tool_input": {"file_path": str(repo / "services/a.py")}})
    result = run_hook(repo, "builder", payload)
    assert result.returncode == 0 and result.stdout.strip() == ""


def test_the_hook_prints_a_deny_decision_for_a_path_out_of_scope(repo: Path) -> None:
    payload = json.dumps({"tool_name": "Edit", "tool_input": {"file_path": str(repo / "AGENTS.md")}})
    out = decision(run_hook(repo, "builder", payload))
    assert out["permissionDecision"] == "deny" and "AGENTS.md" in out["permissionDecisionReason"]


@pytest.mark.parametrize(
    ("agent", "payload"),
    [
        ("builder", "not json"),
        ("builder", json.dumps({"tool_input": {}})),
        ("ghost", json.dumps({"tool_input": {"file_path": "services/a.py"}})),
    ],
)
def test_the_hook_fails_closed(repo: Path, agent: str, payload: str) -> None:
    out = decision(run_hook(repo, agent, payload))
    assert out.get("permissionDecision") == "deny"


def test_the_hook_without_an_agent_name_fails_closed(repo: Path) -> None:
    env = {**os.environ, "CLAUDE_PROJECT_DIR": str(repo)}
    result = subprocess.run(
        [sys.executable, str(SCRIPT)], input="{}", text=True, capture_output=True, env=env, check=False
    )
    assert json.loads(result.stdout)["hookSpecificOutput"]["permissionDecision"] == "deny"


@pytest.mark.parametrize(
    ("agent", "path", "allowed"),
    [
        ("builder", "services/fawkes-devex-service/app.py", True),
        ("builder", "tests/unit/test_x.py", True),
        ("builder", ".github/workflows/ci.yml", False),
        ("builder", "AGENTS.md", False),
        ("planner", "docs/ai-sdlc/x/plan.md", True),
        ("planner", "services/x.py", False),
        ("verifier", "docs/ai-sdlc/x/plan.md", False),
        ("operator", "services/x.py", False),
    ],
)
def test_the_repos_own_agents_have_the_scope_they_declare(agent: str, path: str, allowed: bool) -> None:
    assert (scope.decide(ROOT, agent, path) is None) is allowed


DENYING = """---
name: builder
description: "x"
fawkes:
  writes: ["platform/**", "services/**"]
  denies: ["platform/bootstrap/**", "platform/**-application.yaml", "platform/**-applicationset.yaml"]
---
Body.
"""


@pytest.fixture
def denying_repo(tmp_path: Path) -> Path:
    agents = tmp_path / ".agents" / "agents"
    agents.mkdir(parents=True)
    (agents / "builder.md").write_text(DENYING)
    return tmp_path


@pytest.mark.parametrize(
    "path",
    [
        "platform/bootstrap/project-default.yaml",
        "platform/apps/loki/loki-application.yaml",
        "platform/apps/postgresql-application.yaml",
        "platform/apps/python-fawkes-path/python-fawkes-path-prod-applicationset.yaml",
        "platform/apps/../bootstrap/x.yaml",
    ],
)
def test_a_denied_path_inside_writes_is_denied(denying_repo: Path, path: str) -> None:
    reason = scope.decide(denying_repo, "builder", path)
    assert reason and "denies" in reason and "owner" in reason


@pytest.mark.parametrize(
    "path", ["platform/apps/loki/values.yaml", "platform/apps/loki/templates/app.yaml", "services/a.py"]
)
def test_a_path_inside_writes_and_outside_denies_is_allowed(denying_repo: Path, path: str) -> None:
    assert scope.decide(denying_repo, "builder", path) is None


def test_a_symlink_cannot_route_a_write_around_denies(denying_repo: Path) -> None:
    (denying_repo / "platform" / "bootstrap").mkdir(parents=True)
    (denying_repo / "services").mkdir()
    (denying_repo / "services" / "link").symlink_to(denying_repo / "platform" / "bootstrap")
    assert scope.decide(denying_repo, "builder", "services/link/x.yaml")  # resolves into platform/bootstrap


def test_an_agent_without_denies_is_unchanged(repo: Path) -> None:
    assert scope.load_denies(repo, "builder") == []


def test_denies_that_is_not_a_list_fails_closed(tmp_path: Path) -> None:
    agents = tmp_path / ".agents" / "agents"
    agents.mkdir(parents=True)
    (agents / "builder.md").write_text(
        DENYING.replace(
            'denies: ["platform/bootstrap/**", "platform/**-application.yaml", "platform/**-applicationset.yaml"]',
            'denies: "platform/**"',
        )
    )
    with pytest.raises(scope.ScopeError, match="denies"):
        scope.load_denies(tmp_path, "builder")


def test_the_repos_builder_cannot_write_argocd_application_manifests() -> None:
    for path in [
        "platform/bootstrap/platform-applications.yaml",
        "platform/apps/tekton/tekton-application.yaml",
        "platform/apps/kyverno/kyverno-policies-audit-application.yaml",
        "platform/apps/python-fawkes-path/python-fawkes-path-beta-applicationset.yaml",
        "platform/networking/external-dns/helm-release.yaml",
        "extensions/ai/rag-service-application.yaml",
    ]:
        assert scope.decide(ROOT, "builder", path), path
    assert scope.decide(ROOT, "builder", "platform/apps/tekton/values.yaml") is None
