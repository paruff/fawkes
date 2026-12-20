"""The golden-path pipeline takes `nodejs` as a language (#2992, AC-BETA-02).

Same pipeline, one more `language` value: a Node.js test task, a dependency audit, and a
Node-aware Sonar scan. Python and Java stay as they are (test_pipeline_language_param.py).
"""

from pathlib import Path

import yaml

PIPELINE = Path(__file__).resolve().parents[2] / "platform" / "apps" / "tekton" / "golden-path-pipeline.yaml"
# Node 24, the major the Buildpacks build pins with BP_NODE_VERSION=24.*, so tests run on what ships.
NODE_IMAGE = "docker.io/library/node:24.22.3-alpine"
TASK = "lint-and-test-nodejs"


def load() -> dict:
    docs = [d for d in yaml.safe_load_all(PIPELINE.read_text()) if d and d.get("kind") == "Pipeline"]
    assert len(docs) == 1
    return docs[0]["spec"]


def tasks() -> dict:
    return {t["name"]: t for t in load()["tasks"]}


def scripts(task: dict) -> str:
    return "\n".join(s["script"] for s in task["taskSpec"]["steps"])


def test_nodejs_task_is_selected_by_language() -> None:
    (guard,) = tasks()[TASK]["when"]
    assert guard["input"] == "$(params.language)" and guard["operator"] == "in"
    assert guard["values"] == ["nodejs"]


def test_nodejs_task_runs_on_the_pinned_node_image_from_the_lock_file() -> None:
    steps = tasks()[TASK]["taskSpec"]["steps"]
    assert steps and all(s["image"] == NODE_IMAGE for s in steps)
    script = scripts(tasks()[TASK])
    assert "npm ci" in script, "install from package-lock.json, not npm install"
    assert "npm run lint" in script and "npm test" in script


def test_nodejs_task_audits_dependencies_at_the_beta_bar() -> None:
    # AC-BETA-06: no high or critical finding in a deployed image; mediums do not block.
    assert "npm audit" in scripts(tasks()[TASK])
    assert "--audit-level=high" in scripts(tasks()[TASK])


def test_later_tasks_wait_for_the_nodejs_task() -> None:
    t = tasks()
    for name in ("sonar-scan", "build-and-push"):
        assert TASK in t[name]["runAfter"], name


def test_sonar_scan_knows_nodejs_paths_and_coverage() -> None:
    script = tasks()["sonar-scan"]["taskSpec"]["steps"][0]["script"]
    assert "nodejs)" in script
    assert "sonar.javascript.lcov.reportPaths=coverage/lcov.info" in script
    assert "src/main/java" in script and "sonar.python.coverage.reportPaths" in script


def test_language_parameter_describes_nodejs() -> None:
    param = next(p for p in load()["params"] if p["name"] == "language")
    assert "nodejs" in param["description"]
