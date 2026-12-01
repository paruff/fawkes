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
    assert doc["spec"]["template"]["spec"]["project"] == "golden-paths"
    assert doc["spec"]["syncPolicy"]["applicationsSync"] == "create-update"  # #2323


def test_path_based_applications_lists_no_golden_path() -> None:
    text = (BOOTSTRAP / "path-based-applications.yaml").read_text()
    listed = [ln for ln in text.splitlines() if "path:" in ln and "fawkes-path" in ln]
    assert not listed, f"golden paths belong in golden-paths: {listed}"
