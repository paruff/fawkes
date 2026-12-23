"""dora-metrics builds on Alpine and takes OS fixes at build time (#3124, AC-BETA-06).

On Debian the image carried 95 high findings, 85 of them in OS packages with no fixed version.
"""

import re
from pathlib import Path

DOCKERFILE = (Path(__file__).resolve().parents[2] / "services" / "dora-metrics" / "Dockerfile").read_text()


def test_the_image_builds_on_a_pinned_alpine_python() -> None:
    bases = re.findall(r"^FROM (\S+)", DOCKERFILE, re.MULTILINE)
    assert bases, "no FROM"
    for base in bases:
        assert re.fullmatch(r"python:3\.13\.\d+-alpine3\.\d+", base), base


def test_the_build_applies_os_updates() -> None:
    assert "apk upgrade --no-cache" in DOCKERFILE


def test_the_image_runs_as_the_user_its_deployment_expects() -> None:
    """The Deployment sets runAsUser and runAsGroup 1000."""
    assert "addgroup -g 1000 dora" in DOCKERFILE
    assert "adduser -D -u 1000 -G dora dora" in DOCKERFILE
    assert re.search(r"^USER dora$", DOCKERFILE, re.MULTILINE)


def test_the_github_cli_is_the_pinned_official_release() -> None:
    """Trivy skips programs apk installed, so Alpine's github-cli package would hide its own findings."""
    assert "github-cli" not in re.sub(r"^#.*$", "", DOCKERFILE, flags=re.MULTILINE)
    assert re.search(r"^ARG GH_VERSION=\d+\.\d+\.\d+$", DOCKERFILE, re.MULTILINE)
    assert len(re.findall(r"sha=[0-9a-f]{64}\b", DOCKERFILE)) == 2
    assert "sha256sum -c -" in DOCKERFILE


def test_the_health_check_needs_no_curl() -> None:
    assert "curl" not in DOCKERFILE
    assert "urllib.request" in DOCKERFILE
