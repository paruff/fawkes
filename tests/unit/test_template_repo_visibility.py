"""A repo the pipeline builds must be public: fetch-source clones anonymously (#2354).

PipelineRun scaffolded-fawkes-path-8gtwk failed with "could not read Username" because
publish:github created the repo private.
"""

from pathlib import Path

import yaml

TEMPLATES = Path(__file__).resolve().parents[2] / "templates"


def test_python_service_publishes_a_public_repo() -> None:
    template = yaml.safe_load((TEMPLATES / "python-service" / "template.yaml").read_text())
    publish = next(s for s in template["spec"]["steps"] if s["action"] == "publish:github")
    assert publish["input"]["repoVisibility"] == "public"
