"""A push to a Beta language repo starts the shared pipeline with that language (#2352)."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
DOCS = list(yaml.safe_load_all((ROOT / "platform/apps/tekton/eventlistener-github-skeleton.yaml").read_text()))

JAVA_PARAMS = {
    "language": "java",
    "repo-url": "https://github.com/uFawkes/java-fawkes-path.git",
    "image-name": "ghcr.io/paruff/java-fawkes-path",
    "gitops-repo": "uFawkes/java-fawkes-path-gitops",
    "app-repo": "uFawkes/java-fawkes-path",
}


def _doc(kind: str, name: str) -> dict:
    return next(d for d in DOCS if d and d["kind"] == kind and d["metadata"]["name"] == name)


def test_java_push_trigger_filters_main_of_the_java_repo():
    triggers = {t["name"]: t for t in _doc("EventListener", "github-push-listener")["spec"]["triggers"]}
    java = triggers["github-push-java-trigger"]
    cel = next(i for i in java["interceptors"] if i["ref"]["name"] == "cel")
    assert "refs/heads/main" in cel["params"][0]["value"]
    assert "uFawkes/java-fawkes-path'" in cel["params"][0]["value"]
    assert "python-fawkes-path" not in cel["params"][0]["value"]
    assert java["template"]["ref"] == "github-push-java-template"
    assert any(i["ref"]["name"] == "github" for i in java["interceptors"]), "the HMAC check must stay"


def test_java_template_starts_the_shared_pipeline_with_java_values():
    run = _doc("TriggerTemplate", "github-push-java-template")["spec"]["resourcetemplates"][0]
    assert run["spec"]["pipelineRef"] == {"name": "python-fawkes-path-pipeline"}
    params = {p["name"]: p["value"] for p in run["spec"]["params"]}
    assert params.pop("revision") == "$(tt.params.git-revision)"
    assert params == JAVA_PARAMS


def test_the_admission_policy_allows_exactly_the_java_values():
    policy = _doc("ValidatingAdmissionPolicy", "github-listener-pipelineruns")
    expr = next(v["expression"] for v in policy["spec"]["validations"] if "param" in v["message"])
    for name, value in JAVA_PARAMS.items():
        assert f'"{name}"' in expr and f'"{value}"' in expr, name


NODEJS_PARAMS = {
    "language": "nodejs",
    "repo-url": "https://github.com/uFawkes/nodejs-fawkes-path.git",
    "image-name": "ghcr.io/paruff/nodejs-fawkes-path",
    "gitops-repo": "uFawkes/nodejs-fawkes-path-gitops",
    "app-repo": "uFawkes/nodejs-fawkes-path",
}


def _triggers() -> dict:
    return {t["name"]: t for t in _doc("EventListener", "github-push-listener")["spec"]["triggers"]}


def test_nodejs_push_trigger_filters_main_of_the_nodejs_repo():
    node = _triggers()["github-push-nodejs-trigger"]
    cel = next(i for i in node["interceptors"] if i["ref"]["name"] == "cel")
    assert "refs/heads/main" in cel["params"][0]["value"]
    assert "uFawkes/nodejs-fawkes-path'" in cel["params"][0]["value"]
    assert "java-fawkes-path" not in cel["params"][0]["value"]
    assert node["template"]["ref"] == "github-push-nodejs-template"
    assert any(i["ref"]["name"] == "github" for i in node["interceptors"]), "the HMAC check must stay"


def test_nodejs_template_starts_the_shared_pipeline_with_nodejs_values():
    run = _doc("TriggerTemplate", "github-push-nodejs-template")["spec"]["resourcetemplates"][0]
    assert run["spec"]["pipelineRef"] == {"name": "python-fawkes-path-pipeline"}
    params = {p["name"]: p["value"] for p in run["spec"]["params"]}
    assert params.pop("revision") == "$(tt.params.git-revision)"
    assert params == NODEJS_PARAMS


def test_the_admission_policy_allows_the_nodejs_values_and_still_the_java_ones():
    policy = _doc("ValidatingAdmissionPolicy", "github-listener-pipelineruns")
    expr = next(v["expression"] for v in policy["spec"]["validations"] if "param" in v["message"])
    for params in (NODEJS_PARAMS, JAVA_PARAMS):
        for name, value in params.items():
            assert f'"{name}"' in expr and f'"{value}"' in expr, (name, value)


def test_the_scaffolded_trigger_leaves_the_nodejs_repo_to_its_own_trigger():
    scaffolded = _triggers()["github-push-scaffolded-trigger"]
    cel = next(i for i in scaffolded["interceptors"] if i["ref"]["name"] == "cel")
    assert "uFawkes/nodejs-fawkes-path" in cel["params"][0]["value"]
