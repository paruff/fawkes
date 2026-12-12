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
