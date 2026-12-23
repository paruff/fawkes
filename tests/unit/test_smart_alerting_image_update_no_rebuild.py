"""Merging smart-alerting's image update must not build another image.

The golden path writes the new tag to services/smart-alerting/k8s/deployment.yaml, inside the folder whose
changes start the build. Each merged update built the same code again and opened the next update PR.
"""

import re
from pathlib import Path

import pytest
import yaml

WORKFLOW = Path(__file__).resolve().parents[2] / ".github/workflows/smart-alerting-ci.yml"


def _push_paths() -> list[str]:
    # YAML 1.1 reads the bare key `on` as True
    return yaml.safe_load(WORKFLOW.read_text())[True]["push"]["paths"]


def _starts_build(changed: list[str]) -> bool:
    """GitHub's rule: for each file the last matching pattern wins, and one included file starts the run."""

    def included(path: str) -> bool:
        result = False
        for pattern in _push_paths():
            regex = re.escape(pattern.removeprefix("!")).replace(r"\*\*", ".*").replace(r"\*", "[^/]*")
            if re.fullmatch(regex, path):
                result = not pattern.startswith("!")
        return result

    return any(included(path) for path in changed)


def test_an_image_update_does_not_start_a_build():
    assert not _starts_build(["services/smart-alerting/k8s/deployment.yaml"])


@pytest.mark.parametrize(
    "path",
    [
        "services/smart-alerting/app/main.py",
        "services/smart-alerting/rules/example-cascade.yaml",
        "services/smart-alerting/Dockerfile",
        "services/smart-alerting/requirements.txt",
        ".github/workflows/smart-alerting-ci.yml",
        ".github/workflows/reusable-python-service-golden-path.yml",
    ],
)
def test_a_change_to_the_image_or_its_build_starts_a_build(path):
    assert _starts_build([path])


def test_a_commit_with_both_code_and_manifest_starts_a_build():
    assert _starts_build(["services/smart-alerting/k8s/deployment.yaml", "services/smart-alerting/app/main.py"])
