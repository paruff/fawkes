"""The python-service template scaffolds what paruff/python-fawkes-path runs (#2352).

tests/fixtures/python-fawkes-path is a snapshot of the reference repo's shared app
files at the commit in REFERENCE_SHA. Rendering the template with the reference's own
values must reproduce it. To refresh: copy the files from the reference repo, update
REFERENCE_SHA, then re-derive the skeleton so this test passes again.
"""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SKELETON = ROOT / "templates" / "python-service" / "skeleton"
SNAPSHOT = ROOT / "tests" / "fixtures" / "python-fawkes-path"
VALUES = {
    "name": "python-fawkes-path",
    "port": "8000",
    "description": "Minimal service to validate the Fawkes deployment pipeline",
}
# The template has no Dockerfile: services build with Cloud Native Buildpacks and start from the Procfile (#3220).
SHARED = [
    "app/__init__.py",
    "app/main.py",
    "requirements.txt",
    "requirements-dev.txt",
    "pytest.ini",
    "tests/__init__.py",
    "tests/unit/__init__.py",
    "tests/unit/test_main.py",
]
PLACEHOLDER = re.compile(r"\$\{\{\s*values\.(\w+)\s*\}\}")


def render(text: str) -> str:
    return PLACEHOLDER.sub(lambda m: VALUES[m.group(1)], text)  # KeyError = unknown placeholder


def test_snapshot_is_pinned_to_a_reference_commit() -> None:
    assert re.fullmatch(r"[0-9a-f]{40}", (SNAPSHOT / "REFERENCE_SHA").read_text().strip())


@pytest.mark.parametrize("name", SHARED)
def test_template_renders_to_the_reference_file(name: str) -> None:
    rendered = render((SKELETON / name).read_text())
    assert rendered == (SNAPSHOT / name).read_text(), f"{name} differs from the reference repo"
