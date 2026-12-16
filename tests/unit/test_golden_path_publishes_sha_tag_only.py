"""The golden path publishes each image under its commit SHA only (#3147).

A moving `latest` tag breaks the no-`latest` rule in AGENTS.md section 5 and gives anyone who writes it into a
manifest an image that changes with no Git change. Everything downstream must use the build's own tag.
"""

from pathlib import Path

import yaml

WORKFLOWS = Path(__file__).resolve().parents[2] / ".github" / "workflows"
GOLDEN_PATH = WORKFLOWS / "reusable-python-service-golden-path.yml"


def _jobs() -> dict:
    return yaml.safe_load(GOLDEN_PATH.read_text())["jobs"]


def _tag_rules() -> list[str]:
    steps = _jobs()["build"]["steps"]
    meta = next(s for s in steps if s.get("id") == "meta")
    return [line.strip() for line in meta["with"]["tags"].splitlines() if line.strip()]


def test_the_image_is_tagged_with_its_commit_sha() -> None:
    assert "type=sha,prefix=" in _tag_rules()


def test_no_latest_tag_is_published() -> None:
    assert [rule for rule in _tag_rules() if "latest" in rule] == []


def test_every_later_job_takes_the_tag_from_the_build() -> None:
    for name in ("sbom", "sign-and-attest"):
        assert _jobs()[name]["with"]["image-tag"] == "${{ needs.build.outputs.image_tag }}", name
    scan = _jobs()["security-scan"]["with"]["image-ref"]
    assert scan.endswith(":${{ needs.build.outputs.image_tag }}")
