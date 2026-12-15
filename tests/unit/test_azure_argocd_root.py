"""The AKS Argo CD release has its own Terraform root, remote state and SSO values (#2190).

infra/terraform/argocd is the local-dev entry point and has no backend, so CI never plans
it. infra/azure-argocd is the AKS root: Azure state, the shared module, AKS overrides.
"""

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
AKS = ROOT / "infra/azure-argocd"
HOST = "argocd.platform.ufawkes.dev"


def _values() -> dict:
    return yaml.safe_load((AKS / "values-aks.yaml").read_text())


def test_root_keeps_state_in_azure_and_calls_the_shared_module() -> None:
    """A backend makes CI plan this root; the module call carries the AKS overrides."""
    text = (AKS / "main.tf").read_text()
    assert re.search(r'backend\s+"azurerm"', (AKS / "backend.tf").read_text())
    assert re.search(r'source\s*=\s*"\.\./terraform/argocd"', text)
    assert "values-aks.yaml" in text
    assert "extra_values_files" in text


def test_every_variable_is_described() -> None:
    """AGENTS.md: every variable has a description."""
    text = (AKS / "variables.tf").read_text()
    for block in re.findall(r'variable "[^"]+" \{(.*?)\n\}', text, re.DOTALL):
        assert "description" in block


def test_host_and_tls_use_the_platform_domain_and_cert_manager() -> None:
    values = _values()
    ingress = values["server"]["ingress"]
    assert values["global"]["domain"] == HOST
    assert HOST in ingress["hosts"]
    assert ingress["tls"] is True
    assert ingress["annotations"]["cert-manager.io/cluster-issuer"] == "letsencrypt-prod"
    assert ingress["annotations"]["nginx.ingress.kubernetes.io/ssl-redirect"] == "true"


def test_dex_signs_in_with_github_for_the_ufawkes_org_only() -> None:
    values = _values()
    assert values["dex"]["enabled"] is True
    cm = values["configs"]["cm"]
    assert cm["url"] == f"https://{HOST}"
    dex = yaml.safe_load(cm["dex.config"])
    (connector,) = dex["connectors"]
    assert connector["type"] == "github"
    assert connector["config"]["orgs"] == [{"name": "uFawkes", "teams": ["developers", "approvers"]}]


def test_oauth_credentials_come_from_a_secret_never_the_file() -> None:
    """The client secret is read from a Kubernetes Secret filled by External Secrets."""
    text = (AKS / "values-aks.yaml").read_text()
    dex = yaml.safe_load(_values()["configs"]["cm"]["dex.config"])
    config = dex["connectors"][0]["config"]
    assert config["clientSecret"] == "$argocd-github-oauth:clientSecret"
    assert config["clientID"] == "$argocd-github-oauth:clientID"
    assert not re.search(r"Ov23li\w+", text), "no client id literal; it is stored with the secret"


def test_roles_map_the_two_teams_and_default_to_no_access() -> None:
    rbac = _values()["configs"]["rbac"]
    assert rbac["policy.default"] == ""
    csv = rbac["policy.csv"]
    assert "g, uFawkes:developers, role:developer" in csv
    assert "g, uFawkes:approvers, role:approver" in csv


def test_developers_cannot_sync_outside_their_project() -> None:
    """Developers sync only golden-paths apps; the approver is the broader role."""
    csv = _values()["configs"]["rbac"]["policy.csv"]
    assert "p, role:developer, applications, sync, golden-paths/*, allow" in csv
    assert "p, role:developer, applications, sync, */*" not in csv
    assert "g, role:approver, role:developer" in csv
    assert "p, role:approver, applications, sync, */*, allow" in csv


def test_oauth_secret_is_synced_from_openbao_with_the_argocd_label() -> None:
    """Argo CD only reads $secret:key from a Secret labelled part-of: argocd."""
    docs = list(yaml.safe_load_all((ROOT / "platform/apps/openbao-secrets/externalsecrets.yaml").read_text()))
    (es,) = [d for d in docs if d and d["metadata"]["name"] == "argocd-github-oauth"]
    assert es["metadata"]["namespace"] == "argocd"
    assert es["spec"]["dataFrom"] == [{"extract": {"key": "argocd/argocd-github-oauth"}}]
    labels = es["spec"]["target"]["template"]["metadata"]["labels"]
    assert labels["app.kubernetes.io/part-of"] == "argocd"


def test_the_built_in_admin_password_login_is_off() -> None:
    # #2437 rule 3: the UI is public behind HTTPS, so GitHub is the only way in. The module's
    # local-dev values leave `admin.enabled: "true"`, which would keep the initial-admin-secret
    # password route open on argocd.platform.ufawkes.dev (#3052). Recovery is a values edit.
    assert _values()["configs"]["cm"]["admin.enabled"] == "false"


def _quantity_mi(value: str) -> int:
    assert value.endswith("Mi"), f"expected a Mi quantity, got {value}"
    return int(value[: -len("Mi")])


def test_dex_has_the_memory_to_start() -> None:
    # On 2026-12-15 Dex never listened on 5556 (GitHub sign-in: connection refused). With a 128Mi limit the
    # container's file cache sat at the limit (5M refaults a minute, 99% of CPU in the kernel) because the
    # 267 MB argocd-dex binary it runs cannot stay resident. 512Mi is the floor (#3052).
    resources = _values()["dex"]["resources"]
    assert _quantity_mi(resources["limits"]["memory"]) >= 512
    assert _quantity_mi(resources["requests"]["memory"]) >= 256


def test_developers_sync_staging_only_and_approvers_sync_production() -> None:
    """One AppProject per environment is what lets RBAC tell them apart (#3053)."""
    csv = _values()["configs"]["rbac"]["policy.csv"]
    assert "p, role:developer, applications, sync, golden-paths-staging/*, allow" in csv
    assert "golden-paths-prod" not in "\n".join(ln for ln in csv.splitlines() if "role:developer" in ln)
    assert "p, role:approver, applications, sync, golden-paths-prod/*, allow" in csv
