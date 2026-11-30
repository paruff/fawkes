"""The tekton Application can report Synced on a cluster that has run the pipeline (#1661)."""

import re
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


def test_vendored_releases_match_their_file_names_and_the_docs() -> None:
    """The file name, its images, the kustomization, README and inventory name one version (ADR-040)."""
    resources = yaml.safe_load((TEKTON / "kustomization.yaml").read_text())["resources"]
    upstream = [TEKTON / entry for entry in resources if entry.startswith("upstream/")]
    assert sorted(upstream) == sorted((TEKTON / "upstream").iterdir())
    versions: dict[str, str] = {}
    for path in upstream:
        name, version = path.stem.rsplit("-", 1)
        tags = set(re.findall(r"ghcr\.io/tektoncd/(?:pipeline|triggers)/[\w-]+:(v[\d.]+)@sha256:", path.read_text()))
        assert tags == {version}, path.name
        product = {"pipeline": "Pipelines", "triggers": "Triggers", "triggers-interceptors": "Triggers"}[name]
        assert versions.setdefault(product, version) == version, path.name
    readme = (TEKTON / "README.md").read_text()
    inventory = (TEKTON.parents[2] / "docs/ai-sdlc/version-currency/inventory.md").read_text()
    for product, version in versions.items():
        assert f"Tekton {product} {version}" in readme
        assert re.search(rf"^\| Tekton {product} \|[^|]*\| {re.escape(version)} ", inventory, re.MULTILINE), product
