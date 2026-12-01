"""gitops-promote must find deployment.yaml in a kustomize base/ layout (#2302).

python-fawkes-path-gitops moved its manifests into base/; the promote step still
ran `sed ... deployment.yaml` at the repo root and failed (PipelineRun 8t9jm).
"""

from pathlib import Path

PIPELINE = Path(__file__).resolve().parents[2] / "platform" / "apps" / "tekton" / "golden-path-pipeline.yaml"


def test_promote_step_edits_base_deployment_when_present() -> None:
    text = PIPELINE.read_text()
    assert "base/deployment.yaml" in text, "promote step cannot edit a base/ layout"
    assert "sed -i" in text and '"$MANIFEST"' in text, "sed must target the resolved manifest path"
