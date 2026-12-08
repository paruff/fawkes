"""sonar-scan must be able to write its working directory (fawkes #1805, criterion 1).

fetch-source clones as root, and sonar-scanner-cli runs as a non-root user, so the
scanner cannot create .scannerwork inside the cloned source. #2617 tried to fix this
with fsGroup in the PipelineRun's PVC spec, but a PVC has no fsGroup field: the API
drops it, and every run has failed at sonar-scan since (AccessDeniedException).
"""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
PIPELINE = ROOT / "platform/apps/tekton/golden-path-pipeline.yaml"
TRIGGERS = ROOT / "platform/apps/tekton/eventlistener-github-skeleton.yaml"


def sonar_step() -> dict:
    docs = yaml.safe_load_all(PIPELINE.read_text())
    pipeline = next(d for d in docs if d and d["kind"] == "Pipeline")
    task = next(t for t in pipeline["spec"]["tasks"] if t["name"] == "sonar-scan")
    return task["taskSpec"]["steps"][0]


def test_scanner_writes_its_working_directory_outside_the_root_owned_source() -> None:
    step = sonar_step()
    assert "-Dsonar.working.directory=/tmp/" in step["script"]
    assert (step.get("securityContext") or {}).get("runAsUser") != 0, "no root needed"


def _pvc_specs(node: object) -> list[dict]:
    if isinstance(node, dict):
        found = [node["volumeClaimTemplate"]["spec"]] if "volumeClaimTemplate" in node else []
        return found + [s for v in node.values() for s in _pvc_specs(v)]
    if isinstance(node, list):
        return [s for v in node for s in _pvc_specs(v)]
    return []


def test_no_pvc_spec_claims_a_pod_only_field() -> None:
    specs = [s for d in yaml.safe_load_all(TRIGGERS.read_text()) for s in _pvc_specs(d)]
    assert specs, "the trigger templates create the source workspace from a volumeClaimTemplate"
    assert all("fsGroup" not in s for s in specs), "fsGroup is a pod field; the API drops it here"
