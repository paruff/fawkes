"""sonar-scan runs on arm64 and amd64 nodes (#3506).

SonarSource publishes its scanner image for amd64 only, so the step runs the Java scanner in
the multi-arch Maven image. The download is pinned by checksum.
"""

import os
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
PIPELINES = [
    "platform/apps/tekton/golden-path-pipeline.yaml",
    *(f"templates/{name}-service/skeleton/tekton-pipeline.yaml" for name in ("java", "nodejs", "python")),
]
MULTI_ARCH = "docker.io/library/maven:"


def sonar_step(path: str) -> dict:
    # the skeletons hold Backstage placeholders, which are still valid YAML
    docs = yaml.safe_load_all((ROOT / path).read_text())
    pipeline = next(d for d in docs if d and d["kind"] == "Pipeline")
    task = next(t for t in pipeline["spec"]["tasks"] if t["name"] == "sonar-scan")
    return task["taskSpec"]["steps"][0]


@pytest.mark.parametrize("path", PIPELINES)
def test_the_scan_uses_a_multi_arch_image(path: str) -> None:
    assert sonar_step(path)["image"].startswith(MULTI_ARCH)


@pytest.mark.parametrize("path", PIPELINES)
def test_the_scan_does_not_run_as_root(path: str) -> None:
    """The Maven image's default user is root; SonarSource's was not."""
    assert sonar_step(path)["securityContext"]["runAsUser"] == 1000


@pytest.mark.parametrize("path", PIPELINES)
def test_a_download_with_the_wrong_checksum_stops_the_step(path: str, tmp_path: Path) -> None:
    curl = tmp_path / "curl"
    curl.write_text('#!/bin/sh\nwhile [ "$1" != -o ]; do shift; done\necho tampered > "$2"\n')
    curl.chmod(0o755)
    jar = tmp_path / "jar"
    jar.write_text(f"#!/bin/sh\ntouch {tmp_path}/unpacked\n")
    jar.chmod(0o755)
    script = sonar_step(path)["script"].replace("/tmp/", f"{tmp_path}/")
    script = script.replace("$(params.sonar-project-key)", "x").replace("$(params.language)", "python")
    result = subprocess.run(
        ["sh", "-c", script],
        env={**os.environ, "PATH": f"{tmp_path}:{os.environ['PATH']}", "SONAR_TOKEN": "unused"},
        capture_output=True,
        text=True,
        timeout=30,
        check=False,  # a failure is what the test expects
    )
    assert result.returncode != 0
    assert "FAILED" in result.stdout + result.stderr
    assert not (tmp_path / "unpacked").exists()
