"""One golden-path pipeline, selected by a `language` parameter (#2352).

Python stays the default and unchanged; Java adds a Maven test task and a Java-aware
Sonar scan. Later languages add a task, not a pipeline.
"""

from pathlib import Path

import yaml

PIPELINE = Path(__file__).resolve().parents[2] / "platform" / "apps" / "tekton" / "golden-path-pipeline.yaml"
MAVEN_IMAGE = "docker.io/library/maven:3.9.11-eclipse-temurin-21"


def load() -> dict:
    docs = [d for d in yaml.safe_load_all(PIPELINE.read_text()) if d and d.get("kind") == "Pipeline"]
    assert len(docs) == 1
    return docs[0]["spec"]


def tasks(spec: dict) -> dict:
    return {t["name"]: t for t in spec["tasks"]}


def when_values(task: dict) -> list[str]:
    (guard,) = task["when"]
    assert guard["input"] == "$(params.language)" and guard["operator"] == "in"
    return guard["values"]


def test_language_defaults_to_python() -> None:
    param = next(p for p in load()["params"] if p["name"] == "language")
    assert param["default"] == "python"


def test_python_and_java_test_tasks_are_selected_by_language() -> None:
    t = tasks(load())
    assert when_values(t["lint-and-test"]) == ["python"]
    assert when_values(t["lint-and-test-java"]) == ["java"]


def test_java_task_runs_maven_verify_on_a_pinned_image() -> None:
    (step,) = tasks(load())["lint-and-test-java"]["taskSpec"]["steps"]
    assert step["image"] == MAVEN_IMAGE
    assert "mvn -B -ntp verify" in step["script"]


def test_later_tasks_wait_for_whichever_test_task_ran() -> None:
    t = tasks(load())
    for name in ("sonar-scan", "build-and-push"):
        assert {"lint-and-test", "lint-and-test-java"} <= set(t[name]["runAfter"]), name


def test_sonar_scan_chooses_paths_by_language() -> None:
    sonar = tasks(load())["sonar-scan"]
    assert any(p["name"] == "language" for p in sonar["taskSpec"]["params"])
    script = sonar["taskSpec"]["steps"][0]["script"]
    assert "src/main/java" in script and "sonar.python.coverage.reportPaths" in script


def test_the_original_tasks_are_all_still_there() -> None:
    original = {
        "fetch-source",
        "lint-and-test",
        "sonar-scan",
        "build-and-push",
        "scan-image",
        "sign-and-sbom",
        "gitops-promote",
    }
    assert original <= set(tasks(load()))
