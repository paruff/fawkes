"""space-metrics builds on Alpine and takes OS fixes at build time (#3054, AC-BETA-06).

On Debian the image carried 53 high or critical findings in OS packages, none with a fixed version.
"""

import re
from pathlib import Path

DOCKERFILE = (Path(__file__).resolve().parents[2] / "services" / "space-metrics" / "Dockerfile").read_text()


def test_space_metrics_builds_on_a_pinned_alpine_python() -> None:
    bases = re.findall(r"^FROM (\S+)", DOCKERFILE, re.MULTILINE)
    assert bases, "no FROM"
    for base in bases:
        assert re.fullmatch(r"python:3\.13\.\d+-alpine3\.\d+", base), base


def test_space_metrics_applies_os_updates_when_it_builds() -> None:
    assert "apk upgrade --no-cache" in DOCKERFILE


def test_space_metrics_runs_as_the_user_its_deployment_expects() -> None:
    """deployment.yaml sets runAsUser and runAsGroup 1000."""
    assert re.search(r"addgroup -g 1000 space", DOCKERFILE)
    assert re.search(r"adduser -D -u 1000 -G space space", DOCKERFILE)
    assert re.search(r"^USER space$", DOCKERFILE, re.MULTILINE)
