"""A required check must report on every pull request, or the PR can never merge."""

from pathlib import Path

import pytest
import yaml

WORKFLOWS = Path(__file__).resolve().parents[2] / ".github" / "workflows"


@pytest.mark.parametrize("name", ["service-images.yml", "dependency-review.yml"])
def test_pull_request_trigger_has_no_path_filter(name: str) -> None:
    workflow = yaml.safe_load((WORKFLOWS / name).read_text())
    triggers = workflow.get("on", workflow.get(True))  # YAML 1.1 reads `on` as True
    trigger = triggers["pull_request"] or {}
    assert not {"paths", "paths-ignore"} & set(trigger)


def test_images_are_started_not_only_built() -> None:
    assert "scripts/smoke-service-image.sh" in (WORKFLOWS / "service-images.yml").read_text()
