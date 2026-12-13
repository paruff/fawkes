"""Backstage builds TechDocs in its own container, so its image must carry MkDocs (#1805, criterion 5).

app-config sets techdocs.builder: local and generator.runIn: local. The upstream
ghcr.io/backstage/backstage image has no Python, so no docs site was ever built.
"""

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
DOCKERFILE = ROOT / "platform/apps/backstage/image/Dockerfile"
WORKFLOW = ROOT / ".github/workflows/build-backstage-image.yml"
TAG_PREFIX = "backstage-image-v"


def test_image_extends_the_pinned_upstream_backstage_image() -> None:
    text = DOCKERFILE.read_text()
    match = re.search(r"^FROM\s+(\S+)", text, re.MULTILINE)
    assert match, "the Dockerfile has no FROM line"
    base = match.group(1)
    assert base.startswith("ghcr.io/backstage/backstage:")
    assert base.split(":", 1)[1] not in {"latest", "main"}


def test_image_installs_pinned_techdocs_core_and_puts_mkdocs_on_path() -> None:
    text = DOCKERFILE.read_text()
    assert re.search(r"mkdocs-techdocs-core==\d+\.\d+\.\d+", text)
    assert re.search(r"^ENV PATH=\S*venv/bin:", text, re.MULTILINE), "the backend runs `mkdocs` from PATH"


def test_image_runs_as_the_unprivileged_node_user() -> None:
    users = re.findall(r"^USER\s+(\S+)", DOCKERFILE.read_text(), re.MULTILINE)
    assert users and users[-1] == "node"


def test_a_release_tag_builds_and_pushes_the_image() -> None:
    wf = yaml.safe_load(WORKFLOW.read_text())
    on = wf[True] if True in wf else wf["on"]  # PyYAML reads the `on:` key as True
    assert on["push"]["tags"] == [f"{TAG_PREFIX}*"]
    job = next(iter(wf["jobs"].values()))
    assert job["timeout-minutes"]
    build = next(s for s in job["steps"] if "docker/build-push-action" in s.get("uses", ""))
    assert build["with"]["context"] == "./platform/apps/backstage/image"
    assert "ghcr.io/paruff/fawkes-backstage:" in build["with"]["tags"]
    assert "latest" not in build["with"]["tags"]
    for step in job["steps"]:
        if "uses" in step:
            assert re.search(r"@[0-9a-f]{40}", step["uses"]), f"{step['uses']} is not pinned to a SHA"
