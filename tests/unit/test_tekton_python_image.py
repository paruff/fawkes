"""The Python steps of the golden-path pipeline run a patched image (#3116, #3054, AC-BETA-06).

python:3.13.15-slim carried 69 high or critical findings, 22 with a fix and 1 critical
(scanned on fawkes-dev-aks, 2026-12-15). The pipeline and the python-service skeleton's own
pipeline must move together, so a scaffolded service lints and tests with the same image
the platform's golden path does.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PIPELINES = (
    ROOT / "platform/apps/tekton/golden-path-pipeline.yaml",
    ROOT / "templates/python-service/skeleton/tekton-pipeline.yaml",
)
PATCHED = "docker.io/library/python:3.13.18-slim"


def _python_images(path: Path) -> list[str]:
    return re.findall(r"image:\s*(\S*library/python:\S+)", path.read_text())


def test_python_steps_use_the_patched_image() -> None:
    for path in PIPELINES:
        images = _python_images(path)
        assert images, f"{path.name}: no python step found"
        assert set(images) == {PATCHED}, f"{path.relative_to(ROOT)}: {sorted(set(images))}"
