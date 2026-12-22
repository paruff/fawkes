"""Any paruff/<name>-fawkes-path repo gets the shared pipeline; -gitops repos never do (#2354)."""

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
DOCS = list(yaml.safe_load_all((ROOT / "platform/apps/tekton/eventlistener-github-skeleton.yaml").read_text()))


def _doc(kind: str, name: str) -> dict:
    return next(d for d in DOCS if d and d["kind"] == kind and d["metadata"]["name"] == name)


def _trigger() -> dict:
    triggers = {t["name"]: t for t in _doc("EventListener", "github-push-listener")["spec"]["triggers"]}
    return triggers["github-push-scaffolded-trigger"]


def _cel_filter() -> str:
    cel = next(i for i in _trigger()["interceptors"] if i["ref"]["name"] == "cel" and "filter" in str(i["params"]))
    return next(p["value"] for p in cel["params"] if p["name"] == "filter")


def test_trigger_keeps_the_hmac_check_and_main_only():
    assert any(i["ref"]["name"] == "github" for i in _trigger()["interceptors"])
    assert "refs/heads/main" in _cel_filter()


def test_filter_matches_the_naming_rule_only():
    m = re.search(r"matches\('([^']+)'\)", _cel_filter())
    assert m, "the filter must use a name pattern"
    rx = re.compile(m.group(1))
    assert rx.search("uFawkes/orders-fawkes-path")
    assert not rx.search("uFawkes/orders-fawkes-path-gitops")
    assert not rx.search("paruff/python-scaffold-check-3")
    assert not rx.search("someone-else/orders-fawkes-path")
    assert not rx.search("uFawkes/-fawkes-path")


def test_the_two_fixed_repos_are_not_built_twice():
    f = _cel_filter()
    assert "uFawkes/python-fawkes-path" in f and "uFawkes/java-fawkes-path" in f and "!" in f


def test_template_derives_every_value_from_the_pushed_repo():
    run = _doc("TriggerTemplate", "github-push-scaffolded-template")["spec"]["resourcetemplates"][0]
    assert run["spec"]["pipelineRef"] == {"name": "python-fawkes-path-pipeline"}
    assert run["spec"]["taskRunTemplate"]["serviceAccountName"] == "golden-path-pipeline-sa"
    params = {p["name"]: p["value"] for p in run["spec"]["params"]}
    assert set(params) == {"revision", "repo-url", "image-name", "gitops-repo", "app-repo"}
    assert all(v.startswith("$(tt.params.") for v in params.values()), "no fixed values"


def test_admission_policy_ties_every_param_to_app_repo():
    policy = _doc("ValidatingAdmissionPolicy", "github-listener-pipelineruns")
    expr = next(v["expression"] for v in policy["spec"]["validations"] if "param" in v["message"])
    assert "-gitops" in expr and "ghcr.io/" in expr and "-fawkes-path" in expr
