"""The image links to its repo, so ghcr makes the package public with the repo (#2354).

PipelineRun scaffolded-fawkes-path-gtkvj failed in scan-image: trivy got UNAUTHORIZED pulling
a package ghcr had created private and unlinked. Staging cannot pull it either.
"""

from pathlib import Path

DOCKERFILE = Path(__file__).resolve().parents[2] / "templates/python-service/skeleton/Dockerfile"


def test_runtime_image_carries_the_source_label() -> None:
    final = DOCKERFILE.read_text().split("AS runtime")[1]
    line = next((ln for ln in final.splitlines() if "org.opencontainers.image.source" in ln), "")
    assert line.startswith("LABEL "), "the runtime stage needs the label"
    assert "(values.repoUrl | parseRepoUrl).owner" in line and "(values.repoUrl | parseRepoUrl).repo" in line
