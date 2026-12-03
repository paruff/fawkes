"""publish:github rejects unknown inputs, so no template may pass allowedHosts to it (#2354).

The second scaffold run on AKS failed with: instance is not allowed to have the additional
property "allowedHosts". Allowed hosts belong to the RepoUrlPicker parameter, not the action.
"""

from pathlib import Path

import pytest
import yaml

TEMPLATES = Path(__file__).resolve().parents[2] / "templates"


@pytest.mark.parametrize("name", ["python-service", "nodejs-service", "java-service"])
def test_publish_github_input_has_no_allowed_hosts(name: str) -> None:
    template = yaml.safe_load((TEMPLATES / name / "template.yaml").read_text())
    publish = next(s for s in template["spec"]["steps"] if s["action"] == "publish:github")
    assert "allowedHosts" not in publish["input"]
    assert publish["input"]["repoUrl"] == "${{ parameters.repoUrl }}"
