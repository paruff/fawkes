"""The golden path scans the checked-out source for committed credentials before it builds an image."""

from pathlib import Path

import yaml

PIPELINE = Path(__file__).resolve().parents[2] / "platform/apps/tekton/golden-path-pipeline.yaml"
TASK = "secrets-scan"


def tasks() -> dict:
    """The Pipeline's tasks by name."""
    docs = yaml.safe_load_all(PIPELINE.read_text())
    pipeline = next(d for d in docs if d and d["kind"] == "Pipeline")
    return {t["name"]: t for t in pipeline["spec"]["tasks"]}


def test_scan_runs_on_the_source_that_was_cloned() -> None:
    """It starts after the clone and shares the source workspace."""
    task = tasks()[TASK]
    assert task["runAfter"] == ["fetch-source"]
    assert task["workspaces"] == [{"name": "source", "workspace": "source"}]


def test_a_finding_stops_the_image_from_being_built() -> None:
    """build-and-push waits for the scan, and the scan step fails the TaskRun on a finding."""
    assert TASK in tasks()["build-and-push"]["runAfter"]
    step = tasks()[TASK]["taskSpec"]["steps"][0]
    assert "dir" in step["script"] and "--exit-code 0" not in step["script"]
    assert "|| true" not in step["script"]


def test_scanner_image_is_pinned_and_its_output_is_redacted() -> None:
    """No floating tag, and a leaked value is never printed to the public build log."""
    step = tasks()[TASK]["taskSpec"]["steps"][0]
    assert step["image"].rsplit(":", 1)[1] not in {"latest", "main"}
    assert "--redact" in step["script"]
    assert step["timeout"]
