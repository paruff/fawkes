"""CI-gated apply covers the AKS Argo CD root (#2190).

infra/azure-argocd needs a kubeconfig for the Helm provider. CI has none, so the workflow
builds one from the Azure OIDC login (kubelogin, azurecli mode) before planning and applying.
"""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / ".github/workflows/terraform-apply.yml"
KUBECONFIG = "$HOME/.kube/fawkes-dev-aks.config"


def _text() -> str:
    return WORKFLOW.read_text()


def _jobs() -> dict:
    return yaml.safe_load(_text())["jobs"]


def test_root_selection_includes_the_aks_argocd_root() -> None:
    """Without it a change under infra/azure-argocd is never planned or applied."""
    assert "infra/azure-argocd" in _text().split("Select changed root modules", 1)[1].split("Terraform fmt check", 1)[0]


def test_plan_and_apply_jobs_build_an_aks_kubeconfig() -> None:
    """Both jobs need it: the plan reads the live release, the apply changes it."""
    for job in ("terraform-plan", "terraform-apply"):
        steps = _jobs()[job]["steps"]
        runs = "\n".join(s.get("run", "") for s in steps)
        assert "az aks get-credentials" in runs, job
        assert "kubelogin convert-kubeconfig -l azurecli" in runs, job
        assert KUBECONFIG in runs, job


def test_kubeconfig_path_reaches_terraform_as_a_variable() -> None:
    """The plan file records the variable, so plan and apply must agree on the path."""
    for job in ("terraform-plan", "terraform-apply"):
        steps = _jobs()[job]["steps"]
        runs = "\n".join(s.get("run", "") for s in steps)
        assert f'echo "TF_VAR_kubeconfig_path={"$KC"}" >> "$GITHUB_ENV"' in runs, job
        assert 'KC="$HOME/.kube/fawkes-dev-aks.config"' in runs, job
