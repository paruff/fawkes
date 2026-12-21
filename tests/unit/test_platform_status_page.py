"""The nightly platform status page is a Backstage TechDocs site (owner, 2026-12-21).

The golden-path-verification workflow publishes docs/PLATFORM_STATUS.md to the platform-status branch.
Backstage builds TechDocs from that branch for the platform-status component, so the branch needs a
mkdocs.yml next to the page.
"""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
MKDOCS = ROOT / ".techdocs/platform-status/mkdocs.yml"
WORKFLOW = ROOT / ".github/workflows/golden-path-verification.yml"
CATALOG = ROOT / "catalog/platform-status.yaml"
LOCATION = ROOT / "templates/location.yaml"
APPLICATION = ROOT / "platform/apps/backstage/backstage-application.yaml"


def publish_script() -> str:
    jobs = yaml.safe_load(WORKFLOW.read_text())["jobs"]
    (step,) = [
        s
        for s in jobs["publish"]["steps"]
        if s.get("name") == "Publish PLATFORM_STATUS.md to the platform-status branch"
    ]
    return step["run"]


def test_the_site_shows_the_status_page_with_the_techdocs_plugin() -> None:
    site = yaml.safe_load(MKDOCS.read_text())
    assert site["nav"] == [{"Platform status": "PLATFORM_STATUS.md"}]
    assert site["plugins"] == ["techdocs-core"]


def test_the_publish_step_puts_mkdocs_yml_at_the_branch_root() -> None:
    script = publish_script()
    assert "cp .techdocs/platform-status/mkdocs.yml /tmp/publish/mkdocs.yml" in script
    assert "cp /tmp/publish/mkdocs.yml mkdocs.yml" in script
    assert "git add docs/PLATFORM_STATUS.md mkdocs.yml reports/" in script


def test_backstage_builds_the_component_docs_from_the_platform_status_branch() -> None:
    entities = [e for e in yaml.safe_load_all(CATALOG.read_text()) if e]
    (component,) = [e for e in entities if e["kind"] == "Component" and e["metadata"]["name"] == "platform-status"]
    ref = component["metadata"]["annotations"]["backstage.io/techdocs-ref"]
    assert ref == "url:https://github.com/paruff/fawkes/tree/platform-status"
    assert component["spec"]["system"] == "fawkes-platform"


def test_backstage_reads_the_component_through_a_location_it_already_loads() -> None:
    """The running catalog config loads templates/location.yaml, not catalog-info.yaml, and allows Components."""
    location = yaml.safe_load(LOCATION.read_text())
    assert "../catalog/platform-status.yaml" in location["spec"]["targets"]
    app = APPLICATION.read_text()
    assert "https://github.com/paruff/fawkes/blob/main/templates/location.yaml" in app
    assert "allow: [Component, API, Template, Location]" in app
