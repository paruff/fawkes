"""Backstage builds TechDocs in its own container, so its image must carry MkDocs (#1805, criterion 5).

app-config sets techdocs.builder: local and generator.runIn: local. The upstream
ghcr.io/backstage/backstage image has no Python, so no docs site was ever built.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCKERFILE = ROOT / "platform/apps/backstage/image/Dockerfile"
WORKFLOWS = ROOT / ".github/workflows"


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


def test_no_workflow_here_publishes_the_backstage_image() -> None:
    """uFawkes/fawkes-backstage builds, scans and signs it (#3463); a second publisher could overwrite a tag unsigned."""
    workflows = sorted(WORKFLOWS.glob("*.y*ml"))
    assert workflows
    assert [w.name for w in workflows if "ghcr.io/paruff/fawkes-backstage" in w.read_text()] == []
