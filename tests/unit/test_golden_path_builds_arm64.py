"""Fawkes's own service images are published for amd64 and arm64 (#3506).

The dev cluster is moving to arm64 nodes, where an amd64-only image fails with "exec format error".
"""

from pathlib import Path

import pytest
import yaml

WORKFLOWS = Path(__file__).resolve().parents[2] / ".github" / "workflows"
GOLDEN_PATH = WORKFLOWS / "reusable-python-service-golden-path.yml"
BOTH = {"linux/amd64", "linux/arm64"}


def _golden_path() -> dict:
    return yaml.safe_load(GOLDEN_PATH.read_text())


def _default_platforms() -> str:
    # PyYAML reads the bare key `on` as True
    return _golden_path()[True]["workflow_call"]["inputs"]["platforms"]["default"]


def _callers() -> list[tuple[str, dict]]:
    """Every job in the repo that calls the shared golden path."""
    return [
        (path.name, job)
        for path in sorted(WORKFLOWS.glob("*.yml"))
        for job in yaml.safe_load(path.read_text())["jobs"].values()
        if str(job.get("uses", "")).endswith(GOLDEN_PATH.name)
    ]


def test_the_three_service_workflows_are_found() -> None:
    assert {"dora-metrics-ci.yml", "smart-alerting-ci.yml", "space-metrics-ci.yml"} <= {name for name, _ in _callers()}


@pytest.mark.parametrize(("name", "job"), _callers(), ids=lambda v: v if isinstance(v, str) else "")
def test_the_image_is_built_for_both_architectures(name: str, job: dict) -> None:
    platforms = job["with"].get("platforms", _default_platforms())
    assert {p.strip() for p in platforms.split(",")} == BOTH, name


def test_emulation_is_set_up_before_the_build() -> None:
    """The Dockerfiles have RUN steps, which an amd64 runner can only run for arm64 under QEMU."""
    uses = [step.get("uses", "").split("@")[0] for step in _golden_path()["jobs"]["build"]["steps"]]
    assert "docker/setup-qemu-action" in uses
    assert uses.index("docker/setup-qemu-action") < uses.index("docker/build-push-action")
