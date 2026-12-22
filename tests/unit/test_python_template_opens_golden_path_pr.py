"""Scaffolding a Python service also opens its golden-paths config PR (#2599, task 3).

A directory in platform/apps/golden-paths deploys once it holds config.yaml (#2300). The template
now renders that file for the new service and opens a pull request adding it to the platform repo.
A person still reviews and merges it: nothing here may merge it automatically.
"""

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
TEMPLATE = ROOT / "templates" / "python-service" / "template.yaml"
CONFIG = ROOT / "templates" / "python-service" / "golden-path-config" / "config.yaml"
REFERENCE = ROOT / "platform" / "apps" / "golden-paths" / "python-fawkes-path" / "config.yaml"
REPO = "${{ (parameters.repoUrl | parseRepoUrl).repo }}"
OWNER = "${{ (parameters.repoUrl | parseRepoUrl).owner }}"
PLACEHOLDER = re.compile(r"\$\{\{\s*values\.(\w+)\s*\}\}")


def _steps() -> list[dict]:
    return yaml.safe_load(TEMPLATE.read_text())["spec"]["steps"]


def _step(step_id: str) -> dict:
    return next(s for s in _steps() if s["id"] == step_id)


def test_config_pr_comes_after_the_gitops_repo_exists():
    ids = [s["id"] for s in _steps()]
    assert ids.index("publish-gitops") < ids.index("fetch-golden-path") < ids.index("golden-path-pr")
    fetch = _step("fetch-golden-path")
    assert fetch["action"] == "fetch:template"
    assert fetch["input"]["url"] == "./golden-path-config"
    assert fetch["input"]["targetPath"] == "./golden-path"
    assert fetch["input"]["values"] == {"name": REPO, "owner": OWNER}


def test_config_pr_adds_one_golden_path_directory_to_the_platform_repo():
    pr = _step("golden-path-pr")
    assert pr["action"] == "publish:github:pull-request"
    assert pr["input"]["repoUrl"] == "github.com?owner=uFawkes&repo=fawkes"
    assert pr["input"]["sourcePath"] == "./golden-path"
    assert pr["input"]["targetPath"] == f"platform/apps/golden-paths/{REPO}"
    assert pr["input"]["branchName"] == f"golden-path/{REPO}"


def test_config_pr_is_left_for_a_person_to_merge():
    pr = _step("golden-path-pr")
    assert not [key for key in pr["input"] if "merge" in key.lower()]
    assert pr["input"].get("draft") is not True  # a reviewer is asked straight away


def test_rendered_config_has_the_shape_the_applicationset_reads():
    rendered = yaml.safe_load(
        PLACEHOLDER.sub(lambda m: {"name": "demo-fawkes-path", "owner": "uFawkes"}[m.group(1)], CONFIG.read_text())
    )
    assert rendered == {
        "name": "demo-fawkes-path",
        "repoURL": "https://github.com/uFawkes/demo-fawkes-path-gitops.git",
        "targetRevision": "main",
    }
    assert set(rendered) == set(yaml.safe_load(REFERENCE.read_text()))
