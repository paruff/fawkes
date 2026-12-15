"""Each golden path runs in staging and in production (#3053; design: docs/ai-sdlc/prod-environment/design.md).

Owner decisions of 2026-12-15: staging is overlays/beta in the shared `staging` namespace, production is
overlays/prod in the shared `prod` namespace, and each environment has its own AppProject so RBAC can let
developers sync staging only and approvers sync production.
"""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
BOOTSTRAP = ROOT / "platform" / "bootstrap"
REQUIRED_LABELS = {"app", "version", "component", "managed-by"}


def _appset() -> dict:
    return yaml.safe_load((BOOTSTRAP / "golden-paths-applicationset.yaml").read_text())


def _environments() -> dict[str, dict]:
    """The matrix's list generator elements, keyed by env."""
    generators = _appset()["spec"]["generators"][0]["matrix"]["generators"]
    elements = [e for g in generators if "list" in g for e in g["list"]["elements"]]
    return {e["env"]: e for e in elements}


def _project(env: str) -> dict:
    return yaml.safe_load((BOOTSTRAP / f"project-golden-paths-{env}.yaml").read_text())


def test_matrix_has_a_staging_and_a_prod_environment() -> None:
    assert set(_environments()) == {"staging", "prod"}


def test_staging_deploys_the_beta_overlay_into_the_staging_namespace() -> None:
    staging = _environments()["staging"]
    assert (staging["path"], staging["namespace"]) == ("overlays/beta", "staging")


def test_prod_deploys_the_prod_overlay_into_the_prod_namespace() -> None:
    prod = _environments()["prod"]
    assert (prod["path"], prod["namespace"]) == ("overlays/prod", "prod")


def test_application_is_named_per_environment() -> None:
    assert _appset()["spec"]["template"]["metadata"]["name"] == "{{ .name }}-{{ .env }}"


def test_template_takes_path_namespace_and_project_from_the_environment() -> None:
    spec = _appset()["spec"]["template"]["spec"]
    assert spec["source"]["path"] == "{{ .path }}"
    assert spec["destination"]["namespace"] == "{{ .namespace }}"
    assert spec["project"] == "golden-paths-{{ .env }}"


def test_the_environment_namespace_is_created_and_labelled_by_the_application() -> None:
    sync = _appset()["spec"]["template"]["spec"]["syncPolicy"]
    assert "CreateNamespace=true" in sync["syncOptions"]
    labels = sync["managedNamespaceMetadata"]["labels"]
    assert REQUIRED_LABELS <= set(labels)
    assert labels["managed-by"] == "fawkes"
    assert labels["pod-security.kubernetes.io/enforce"] == "restricted"


def test_each_environment_has_its_own_project_limited_to_its_namespace() -> None:
    for env, namespace in (("staging", "staging"), ("prod", "prod")):
        project = _project(env)
        assert project["kind"] == "AppProject"
        assert project["metadata"]["name"] == f"golden-paths-{env}"
        assert [d["namespace"] for d in project["spec"]["destinations"]] == [namespace]
        assert project["spec"]["sourceRepos"] == ["https://github.com/paruff/*-fawkes-path-gitops.git"]


def test_the_projects_are_part_of_the_bootstrap() -> None:
    resources = yaml.safe_load((BOOTSTRAP / "kustomization.yaml").read_text())["resources"]
    assert {"project-golden-paths-staging.yaml", "project-golden-paths-prod.yaml"} <= set(resources)
