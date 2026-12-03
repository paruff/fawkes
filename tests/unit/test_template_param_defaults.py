"""A parameter with a form default keeps it when the template is run through the API (#2354).

The form fills defaults; POST /api/scaffolder/v2/tasks does not. The Dockerfile then rendered
`EXPOSE ` with no port. Step inputs must fall back with `| default(...)`.
"""

import re
from pathlib import Path

import pytest
import yaml

TEMPLATES = Path(__file__).resolve().parents[2] / "templates"


def _defaults(template_dir: Path, spec: dict) -> dict:
    found = {}
    for page in spec["spec"]["parameters"]:
        ref = page.get("$yaml")
        page = yaml.safe_load((template_dir / ref).read_text()) if ref else page
        for name, prop in (page.get("properties") or {}).items():
            if "default" in prop:
                found[name] = prop["default"]
    return found


@pytest.mark.parametrize("name", ["python-service"])
def test_defaulted_parameters_have_a_fallback(name: str) -> None:
    directory = TEMPLATES / name
    text = (directory / "template.yaml").read_text()
    spec = yaml.safe_load(text)
    for param, default in _defaults(directory, spec).items():
        for expr in re.findall(r"\$\{\{\s*parameters\." + re.escape(param) + r"\b[^}]*\}\}", text):
            assert f"default({default!r}" in expr.replace('"', "'") or f"default({default}" in expr, (
                f"{expr} needs | default({default})"
            )
