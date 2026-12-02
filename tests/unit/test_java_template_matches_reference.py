"""The java-service template scaffolds what paruff/java-fawkes-path runs (#2352).

tests/fixtures/java-fawkes-path is a snapshot of the reference repo's shared app files
at the commit in REFERENCE_SHA. Rendering the template with the reference's own values
must reproduce it. To refresh: copy the files from the reference repo, update
REFERENCE_SHA, then re-derive the skeleton so this test passes again.
"""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SKELETON = ROOT / "templates" / "java-service" / "skeleton"
SNAPSHOT = ROOT / "tests" / "fixtures" / "java-fawkes-path"
VALUES = {
    "name": "java-fawkes-path",
    "description": (
        "Java/Spring Boot golden path - proves the build, scan, sign, push, "
        "and GitOps pipeline for JVM services (fawkes#2032)"
    ),
}
SHARED = sorted(str(p.relative_to(SNAPSHOT)) for p in SNAPSHOT.rglob("*") if p.is_file() and p.name != "REFERENCE_SHA")
PLACEHOLDER = re.compile(r"\$\{\{\s*values\.(\w+)\s*\}\}")


def render(text: str) -> str:
    return PLACEHOLDER.sub(lambda m: VALUES[m.group(1)], text)  # KeyError = unknown placeholder


def test_snapshot_is_pinned_to_a_reference_commit() -> None:
    assert re.fullmatch(r"[0-9a-f]{40}", (SNAPSHOT / "REFERENCE_SHA").read_text().strip())


def test_snapshot_covers_the_app_files() -> None:
    assert len(SHARED) >= 9, SHARED


@pytest.mark.parametrize("name", SHARED)
def test_template_renders_to_the_reference_file(name: str) -> None:
    rendered = render((SKELETON / name).read_text())
    assert rendered == (SNAPSHOT / name).read_text(), f"{name} differs from the reference repo"
