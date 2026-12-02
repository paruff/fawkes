"""A push to a Beta language repo starts the shared pipeline with that language (#2352)."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
DOCS = list(yaml.safe_load_all((ROOT / "platform/apps/tekton/eventlistener-github-skeleton.yaml").read_text()))

JAVA_PARAMS = {
    "language": "java",
    "repo-url": "https://github.com/paruff/java-fawkes-path.git",
    "image-name": "ghcr.io/paruff/java-fawkes-path",
    "gitops-repo": "paruff/java-fawkes-path-gitops",
    "app-repo": "paruff/java-fawkes-path",
}


def _doc(kind: str, name: str) -> dict:
    return next(d for d in DOCS if d and d["kind"] == kind and d["metadata"]["name"] == name)


def test_java_push_trigger_filters_main_of_the_java_repo():
    triggers = {t["name"]: t for t in _doc("EventListener", "github-push-listener")["spec"]["triggers"]}
    java = triggers["github-push-java-trigger"]
    cel = next(i for i in java["interceptors"] if i["ref"]["name"] == "cel")
    assert "refs/heads/main" in cel["params"][0]["value"]
    assert "paruff/java-fawkes-path'" in cel["params"][0]["value"]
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
