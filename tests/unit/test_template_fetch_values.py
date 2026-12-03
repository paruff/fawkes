"""Every template hands the skeleton the values it reads with a filter (#2354).

The skeletons call `values.repoUrl | parseRepoUrl`; when the fetch step did not pass repoUrl the
first scaffold run on AKS failed with "No matching integration configuration for host undefined".
"""

from pathlib import Path

import pytest
import yaml

TEMPLATES = Path(__file__).resolve().parents[2] / "templates"


@pytest.mark.parametrize("name", ["python-service", "nodejs-service", "java-service"])
def test_fetch_step_passes_repo_url(name: str) -> None:
    template = yaml.safe_load((TEMPLATES / name / "template.yaml").read_text())
    fetch = next(s for s in template["spec"]["steps"] if s["action"] == "fetch:template")
    assert fetch["input"]["values"]["repoUrl"] == "${{ parameters.repoUrl }}"
