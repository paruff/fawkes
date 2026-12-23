"""smart-alerting builds on Alpine and takes OS fixes at build time (#3124, AC-BETA-06).

On Debian the image carried 53 high findings in OS packages, none with a fixed version.
"""

import re
from pathlib import Path

DOCKERFILE = (Path(__file__).resolve().parents[2] / "services" / "smart-alerting" / "Dockerfile").read_text()


def test_the_image_builds_on_a_pinned_alpine_python() -> None:
    bases = re.findall(r"^FROM (\S+)", DOCKERFILE, re.MULTILINE)
    assert bases, "no FROM"
    for base in bases:
        assert re.fullmatch(r"python:3\.13\.\d+-alpine3\.\d+", base), base


def test_the_build_applies_os_updates() -> None:
    assert "apk upgrade --no-cache" in DOCKERFILE


def test_the_image_runs_as_the_user_its_deployment_expects() -> None:
    """The Deployment sets runAsUser and runAsGroup 1000."""
    assert "addgroup -g 1000 appuser" in DOCKERFILE
    assert "adduser -D -u 1000 -G appuser appuser" in DOCKERFILE
    assert re.search(r"^USER appuser$", DOCKERFILE, re.MULTILINE)
