"""The nightly platform status page is a Backstage TechDocs site (owner, 2026-12-21).

publish-platform-status.yml, the one writer of the platform-status branch (#3417), publishes docs/PLATFORM_STATUS.md
there after every nightly suite and keeps 14 nights of reports under history/.
Backstage builds TechDocs from that branch for the platform-status component, so the branch needs a
mkdocs.yml next to the page.
"""

import subprocess
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
MKDOCS = ROOT / ".techdocs/platform-status/mkdocs.yml"
WORKFLOWS = ROOT / ".github/workflows"
WORKFLOW = WORKFLOWS / "publish-platform-status.yml"
SUITES = {
    "golden-path-verification.yml",
    "aks-smoke-tests.yml",
    "release-gate-lan.yml",
    "lan-smoke-report.yml",
    "golden-path-acceptance-tests.yml",
    "recovery-checks.yml",
}
CATALOG = ROOT / "catalog/platform-status.yaml"
LOCATION = ROOT / "templates/location.yaml"
APPLICATION = ROOT / "platform/apps/backstage/backstage-application.yaml"


def _load(path: Path) -> dict:
    return yaml.safe_load(path.read_text())


def _steps() -> list[dict]:
    return _load(WORKFLOW)["jobs"]["publish"]["steps"]


def _run(name: str) -> str:
    return next(s for s in _steps() if s.get("name") == name)["run"]


def publish_script() -> str:
    return _run("Publish to the platform-status branch")


def test_the_site_shows_the_status_page_with_the_techdocs_plugin() -> None:
    site = yaml.safe_load(MKDOCS.read_text())
    # TechDocs opens a site at index.html, so a site without index.md never shows in Backstage.
    assert site["nav"] == [{"Platform status": "index.md"}]
    assert site["plugins"] == ["techdocs-core"]


def test_the_publish_step_puts_mkdocs_yml_at_the_branch_root() -> None:
    script = publish_script()
    assert "cp ../.techdocs/platform-status/mkdocs.yml mkdocs.yml" in script


def test_the_published_branch_holds_every_page_the_site_lists(tmp_path: Path) -> None:
    """Runs the publish step against a throwaway remote; the status file keeps its name for the docs that link it."""
    page = "# Platform status\n"
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs/PLATFORM_STATUS.md").write_text(page)
    site_dir = tmp_path / ".techdocs/platform-status"
    site_dir.mkdir(parents=True)
    (site_dir / "mkdocs.yml").write_text(MKDOCS.read_text())
    (tmp_path / "status/history").mkdir(parents=True)
    (tmp_path / "status/history/report.json").write_text("{}")
    remote = tmp_path / "remote.git"

    def run(*command: str, cwd: Path = tmp_path) -> str:
        return subprocess.run(command, cwd=cwd, check=True, capture_output=True, text=True).stdout

    run("git", "init", "-q", "--bare", str(remote))
    run("git", "init", "-q", cwd=tmp_path / "status")
    run("git", "remote", "add", "origin", str(remote), cwd=tmp_path / "status")
    run("bash", "-c", publish_script(), cwd=tmp_path / "status")

    def published(path: str) -> str:
        return run("git", "--git-dir", str(remote), "show", f"platform-status:{path}")

    pages = [name for entry in yaml.safe_load(published("mkdocs.yml"))["nav"] for name in entry.values()]
    assert {name: published(f"docs/{name}") for name in pages} == {"index.md": page}
    assert published("docs/PLATFORM_STATUS.md") == page


def test_the_publisher_runs_after_every_suite_on_main_only() -> None:
    workflow = _load(WORKFLOW)
    on = workflow["on"] if "on" in workflow else workflow[True]  # PyYAML reads the bare key `on` as True
    trigger = on["workflow_run"]
    assert set(trigger["workflows"]) == {_load(WORKFLOWS / f)["name"] for f in SUITES}
    assert trigger["types"] == ["completed"]
    assert trigger["branches"] == ["main"]


def test_only_the_publisher_writes_and_its_runs_are_not_cancelled() -> None:
    workflow = _load(WORKFLOW)
    assert workflow["permissions"] == {"contents": "read"}
    assert workflow["jobs"]["publish"]["permissions"] == {"contents": "write", "actions": "read"}
    assert workflow["concurrency"]["cancel-in-progress"] is False


def test_it_takes_the_suite_report_from_the_run_that_finished() -> None:
    download = next(s for s in _steps() if s.get("with", {}).get("pattern") == "suite-report-*")
    assert download["with"]["run-id"] == "${{ github.event.workflow_run.id }}"
    planes = next(s for s in _steps() if s.get("with", {}).get("pattern") == "golden-path-reports-*")
    assert "Golden Path Verification" in planes["if"]


def test_history_is_kept_with_ordinary_commits() -> None:
    assert "scripts/update-status-history.py" in _run("Update the history and stage every kept report")
    assert "--force" not in publish_script()
    assert "--orphan" not in publish_script()


def test_no_suite_pushes_to_the_status_branch_any_more() -> None:
    for name in SUITES:
        text = (WORKFLOWS / name).read_text()
        assert "push origin platform-status" not in text, name
        assert "generate-platform-status.sh" not in text, name


def test_backstage_builds_the_component_docs_from_the_platform_status_branch() -> None:
    entities = [e for e in yaml.safe_load_all(CATALOG.read_text()) if e]
    (component,) = [e for e in entities if e["kind"] == "Component" and e["metadata"]["name"] == "platform-status"]
    ref = component["metadata"]["annotations"]["backstage.io/techdocs-ref"]
    assert ref == "url:https://github.com/uFawkes/fawkes/tree/platform-status"
    assert component["spec"]["system"] == "fawkes-platform"


def test_backstage_reads_the_component_through_a_location_it_already_loads() -> None:
    """The running catalog config loads templates/location.yaml, not catalog-info.yaml, and allows Components."""
    location = yaml.safe_load(LOCATION.read_text())
    assert "../catalog/platform-status.yaml" in location["spec"]["targets"]
    app = APPLICATION.read_text()
    assert "https://github.com/uFawkes/fawkes/blob/main/templates/location.yaml" in app
    assert "allow: [Component, API, Template, Location]" in app
