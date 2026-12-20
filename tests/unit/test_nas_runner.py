"""The NAS runner guardrails from ADR-041 (#2352).

The repository is public, so the self-hosted runner must never run a job that a fork
can trigger, and the runner container must not be able to reach the NAS's Docker.
"""

import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / ".github" / "workflows" / "golden-path-verification.yml"
LAN_WORKFLOWS = [WORKFLOW, ROOT / ".github" / "workflows" / "release-gate-lan.yml"]
RUNNER = ROOT / "docs" / "runbooks" / "nas-runner"


def test_verification_runs_on_the_lan_runner() -> None:
    job = yaml.safe_load(WORKFLOW.read_text())["jobs"]["verify"]
    assert job["runs-on"] == ["self-hosted", "fawkes-lan"]


@pytest.mark.parametrize("workflow", LAN_WORKFLOWS, ids=lambda p: p.name)
def test_self_hosted_workflow_is_not_fork_triggerable(workflow: Path) -> None:
    doc = yaml.safe_load(workflow.read_text())
    triggers = set(doc.get("on") or doc[True])  # PyYAML reads the bare key `on` as True
    assert triggers <= {"schedule", "workflow_dispatch"}, f"fork-triggerable events: {triggers}"


def test_runner_container_is_not_privileged_and_has_no_docker_socket() -> None:
    service = yaml.safe_load((RUNNER / "compose.yml").read_text())["services"]["runner"]
    assert not service.get("privileged")
    assert not any("docker.sock" in str(v) for v in service.get("volumes", []))
    assert "no-new-privileges:true" in service.get("security_opt", [])


def test_runner_images_are_pinned() -> None:
    dockerfile = (RUNNER / "Dockerfile").read_text()
    assert ":latest" not in dockerfile and "ghcr.io/actions/actions-runner:2." in dockerfile


def test_release_gate_runs_on_the_lan_runner_and_needs_no_install() -> None:
    """The runner image carries the tools (Dockerfile); the gate must not install anything per run."""
    text = LAN_WORKFLOWS[1].read_text()
    job = yaml.safe_load(text)["jobs"]["gate"]
    assert job["runs-on"] == ["self-hosted", "fawkes-lan"]
    assert not any(w in text for w in ("pip install", "apt-get", "apt install", "dl.k8s.io"))
    dockerfile = (RUNNER / "Dockerfile").read_text()
    assert all(pkg in dockerfile for pkg in ("make", "python3-pytest", "python3-yaml", "kubectl"))


def test_runner_image_carries_a_pinned_azure_cli() -> None:
    """The AKS Argo CD plan and apply run on this runner (#2190) and call `az`."""
    dockerfile = (RUNNER / "Dockerfile").read_text()
    assert "azure-cli=" in dockerfile, "install azure-cli at an exact version"
    repo_line = (
        r"signed-by=/etc/apt/keyrings/microsoft\.gpg\] https://packages\.microsoft\.com/repos/azure-cli/ noble main"
    )
    assert re.search(repo_line, dockerfile), "install from Microsoft's azure-cli apt repository, key-signed"


# Events a fork can cause to run a workflow (or that run with a fork's input). A job on the LAN
# runner must never start from one of them.
FORK_TRIGGERABLE = {
    "pull_request",
    "pull_request_target",
    "pull_request_review",
    "pull_request_review_comment",
    "issue_comment",
    "issues",
    "discussion",
    "discussion_comment",
    "fork",
    "watch",
    "merge_group",
}
WORKFLOWS_DIR = ROOT / ".github" / "workflows"


def _load(path: Path) -> dict:
    return yaml.safe_load(path.read_text())


def _triggers(doc: dict) -> dict:
    """The `on:` block as a dict (PyYAML reads the bare key `on` as True)."""
    on = doc.get("on", doc.get(True))
    if isinstance(on, str):
        return {on: None}
    if isinstance(on, list):
        return dict.fromkeys(on)
    return on or {}


def _uses_lan_runner(doc: dict) -> bool:
    for job in (doc.get("jobs") or {}).values():
        runs_on = job.get("runs-on", [])
        labels = [runs_on] if isinstance(runs_on, str) else list(runs_on or [])
        if "fawkes-lan" in labels or "self-hosted" in labels:
            return True
    return False


def _lan_workflows() -> list[Path]:
    return sorted(p for p in WORKFLOWS_DIR.glob("*.y*ml") if _uses_lan_runner(_load(p)))


def _workflow_by_name(name: str) -> Path:
    matches = [p for p in WORKFLOWS_DIR.glob("*.y*ml") if _load(p).get("name") == name]
    assert matches, f"workflow_run names {name!r}, but no workflow has that name"
    return matches[0]


def test_lan_runner_workflows_are_discovered() -> None:
    """Every workflow that names the LAN runner is checked below, not a hand-kept list."""
    found = {p.name for p in _lan_workflows()}
    assert {p.name for p in LAN_WORKFLOWS} <= found


@pytest.mark.parametrize("workflow", _lan_workflows(), ids=lambda p: p.name)
def test_every_lan_runner_workflow_is_fork_safe(workflow: Path) -> None:
    """ADR-041: no self-hosted job may start from an event a fork can cause.

    `push` and `workflow_run` are allowed only for `main`, and a `workflow_run` only when the
    workflows it waits on are themselves fork-safe; a reusable `workflow_call` is not allowed,
    because its caller's trigger would decide.
    """
    triggers = _triggers(_load(workflow))
    bad = FORK_TRIGGERABLE & set(triggers)
    assert not bad, f"{workflow.name} runs on the LAN runner from fork-triggerable events: {sorted(bad)}"
    assert "workflow_call" not in triggers, f"{workflow.name}: a reusable workflow must not run on the LAN runner"
    for event in ("push", "workflow_run"):
        if event in triggers:
            branches = (triggers[event] or {}).get("branches")
            assert branches == ["main"], f"{workflow.name}: {event} must be limited to branches [main], got {branches}"
    if "workflow_run" in triggers:
        for name in triggers["workflow_run"].get("workflows", []):
            upstream = set(_triggers(_load(_workflow_by_name(name))))
            assert not FORK_TRIGGERABLE & upstream, f"{workflow.name} waits on {name!r}, which a fork can trigger"
