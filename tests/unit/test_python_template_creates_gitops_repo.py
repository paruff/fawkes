"""Scaffolding a Python service also creates its <repo>-gitops repo (#2599, task 2).

The golden-paths ApplicationSet deploys overlays/beta to staging and overlays/prod to prod from
`<repo>-gitops`, and the pipeline's gitops-promote step bumps the image in base/deployment.yaml.
The template now fetches templates/python-service/gitops-skeleton after the app repo is published
and publishes it as a second repo. These tests check the steps and that the skeleton renders.
"""

import re
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
TEMPLATE = ROOT / "templates" / "python-service" / "template.yaml"
SKELETON = ROOT / "templates" / "python-service" / "gitops-skeleton"
REPO = "${{ (parameters.repoUrl | parseRepoUrl).repo }}"
OWNER = "${{ (parameters.repoUrl | parseRepoUrl).owner }}"
VALUES = {"name": "demo-fawkes-path", "owner": "paruff", "port": "8000"}
PLACEHOLDER = re.compile(r"\$\{\{\s*values\.(\w+)\s*\}\}")


def _steps() -> list[dict]:
    return yaml.safe_load(TEMPLATE.read_text())["spec"]["steps"]


def _step(step_id: str) -> dict:
    return next(s for s in _steps() if s["id"] == step_id)


def test_gitops_skeleton_is_fetched_after_the_app_repo_is_published():
    ids = [s["id"] for s in _steps()]
    assert ids.index("publish") < ids.index("fetch-gitops") < ids.index("publish-gitops") < ids.index("register")
    fetch = _step("fetch-gitops")
    assert fetch["action"] == "fetch:template"
    assert fetch["input"]["url"] == "./gitops-skeleton"
    assert fetch["input"]["targetPath"] == "./gitops"
    # The pipeline names the image ghcr.io/<owner>/<repo> and the gitops repo <owner>/<repo>-gitops.
    assert fetch["input"]["values"]["name"] == REPO
    assert fetch["input"]["values"]["owner"] == OWNER


def test_gitops_repo_is_published_from_the_fetched_folder_only():
    publish = _step("publish-gitops")
    assert publish["action"] == "publish:github"
    assert publish["input"]["sourcePath"] == "./gitops"
    assert publish["input"]["repoUrl"] == f"github.com?owner={OWNER}&repo={REPO}-gitops"
    # Argo CD has no repository credentials, so it can only read a public gitops repo.
    assert publish["input"]["repoVisibility"] == "public"
    assert "sourcePath" not in _step("publish")["input"]


def _render(dest: Path) -> None:
    for src in SKELETON.rglob("*"):
        if src.is_file():
            out = dest / src.relative_to(SKELETON)
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(PLACEHOLDER.sub(lambda m: VALUES[m.group(1)], src.read_text()))  # KeyError = unknown value


@pytest.mark.skipif(not shutil.which("kubectl"), reason="kubectl renders the kustomization")
@pytest.mark.parametrize(("overlay", "namespace"), [("beta", "staging"), ("prod", "prod")])
def test_skeleton_renders_for_each_environment_the_applicationset_deploys(tmp_path, overlay, namespace):
    _render(tmp_path)
    out = subprocess.run(
        ["kubectl", "kustomize", str(tmp_path / "overlays" / overlay)], capture_output=True, text=True, check=True
    ).stdout
    docs = [d for d in yaml.safe_load_all(out) if d]
    assert {d["metadata"]["namespace"] for d in docs} == {namespace}
    rollout = next(d for d in docs if d["kind"] == "Rollout")
    assert rollout["metadata"]["name"] == "demo-fawkes-path"
    assert rollout["spec"]["strategy"]["canary"]["analysis"]["args"][1] == {"name": "namespace", "value": namespace}
    image = rollout["spec"]["template"]["spec"]["containers"][0]["image"]
    assert image.startswith("ghcr.io/paruff/demo-fawkes-path:")
    # Packages stay private (#2601 option 2): each environment pulls with its ghcr-pull Secret.
    account = next(d for d in docs if d["kind"] == "ServiceAccount")
    assert account["imagePullSecrets"] == [{"name": "ghcr-pull"}]
    kinds = sorted(d["kind"] for d in docs)
    assert kinds == [
        "AnalysisTemplate",
        "AnalysisTemplate",
        "Rollout",
        "Service",
        "Service",
        "ServiceAccount",
        "ServiceMonitor",
    ]


def test_promote_step_can_bump_the_image_in_base_deployment():
    # gitops-promote runs: sed "s|image: <image-name>:.*|image: <image-name>:<tag>|" base/deployment.yaml
    text = (SKELETON / "base" / "deployment.yaml").read_text()
    assert re.search(r"^\s+image: ghcr\.io/\$\{\{ values\.owner \}\}/\$\{\{ values\.name \}\}:\S+$", text, re.MULTILINE)


def test_pull_secret_is_set_by_the_overlays_not_the_base():
    assert "imagePullSecrets" not in (SKELETON / "base" / "deployment.yaml").read_text()
