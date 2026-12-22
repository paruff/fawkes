"""Structure of the golden-paths ApplicationSet (#2300): golden paths have their own set and project."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
BOOTSTRAP = ROOT / "platform" / "bootstrap"
APPSET = BOOTSTRAP / "golden-paths-applicationset.yaml"


def test_golden_paths_applicationset_shape() -> None:
    assert APPSET.exists(), f"{APPSET.relative_to(ROOT)} is missing"
    doc = yaml.safe_load(APPSET.read_text())
    assert doc["kind"] == "ApplicationSet"
    assert doc["spec"]["goTemplateOptions"] == ["missingkey=error"]
    # One project per environment (#3053).
    assert doc["spec"]["template"]["spec"]["project"] == "golden-paths-{{ .env }}"
    assert doc["spec"]["syncPolicy"]["applicationsSync"] == "create-update"  # #2323


def test_path_based_applications_lists_no_golden_path() -> None:
    text = (BOOTSTRAP / "path-based-applications.yaml").read_text()
    listed = [ln for ln in text.splitlines() if "path:" in ln and "fawkes-path" in ln]
    assert not listed, f"golden paths belong in golden-paths: {listed}"


def test_every_golden_path_config_points_at_its_own_gitops_repo() -> None:
    configs = sorted((ROOT / "platform/apps/golden-paths").glob("*/config.yaml"))
    names = {c.parent.name for c in configs}
    assert {"python-fawkes-path", "java-fawkes-path", "nodejs-fawkes-path"} <= names
    for config in configs:
        doc = yaml.safe_load(config.read_text())
        assert doc["name"] == config.parent.name
        assert doc["repoURL"] == f"https://github.com/uFawkes/{config.parent.name}-gitops.git"
        assert doc["targetRevision"] == "main"


def _bootstrap_docs() -> list[dict]:
    docs: list[dict] = []
    for path in sorted(BOOTSTRAP.glob("*.yaml")):
        docs += [d for d in yaml.safe_load_all(path.read_text()) if isinstance(d, dict)]
    return docs


def test_no_applicationset_template_names_the_retired_golden_paths_project() -> None:
    # Every golden-path Application uses golden-paths-staging or -prod since #3115 (#3258).
    sets = [d for d in _bootstrap_docs() if d.get("kind") == "ApplicationSet"]
    assert sets, "no ApplicationSets found in platform/bootstrap"
    for appset in sets:
        project = appset["spec"]["template"]["spec"]["project"]
        assert project != "golden-paths", f"{appset['metadata']['name']} uses the retired project"


def test_the_unused_golden_paths_appproject_is_removed() -> None:
    names = [d["metadata"]["name"] for d in _bootstrap_docs() if d.get("kind") == "AppProject"]
    assert "golden-paths" not in names
    assert {"golden-paths-staging", "golden-paths-prod"} <= set(names)
    kustomization = yaml.safe_load((BOOTSTRAP / "kustomization.yaml").read_text())
    assert "project-golden-paths.yaml" not in kustomization["resources"]
