"""The tekton Application can report Synced on a cluster that has run the pipeline (#1661)."""

import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

TEKTON = Path(__file__).resolve().parents[2] / "platform/apps/tekton"


def test_pipeline_runs_are_ignored_as_extraneous() -> None:
    """Tekton copies the Pipeline's annotations to each run, including Argo CD's tracking id."""
    pipeline = next(
        doc
        for doc in yaml.safe_load_all((TEKTON / "golden-path-pipeline.yaml").read_text())
        if doc and doc["kind"] == "Pipeline"
    )
    assert pipeline["metadata"]["annotations"]["argocd.argoproj.io/compare-options"] == "IgnoreExtraneous"


@pytest.mark.skipif(not shutil.which("kubectl"), reason="kubectl renders the kustomization")
def test_aks_does_not_rewrite_the_triggers_webhook() -> None:
    """AKS's Admissions Enforcer adds selectors to webhooks that do not opt out."""
    rendered = subprocess.run(["kubectl", "kustomize", str(TEKTON)], capture_output=True, text=True, check=True).stdout
    webhook = next(
        doc
        for doc in yaml.safe_load_all(rendered)
        if doc and doc["metadata"]["name"] == "config.webhook.triggers.tekton.dev"
    )
    assert webhook["metadata"]["annotations"]["admissions.enforcer/disabled"] == "true"
