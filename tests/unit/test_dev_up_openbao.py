"""The local cluster from dev-up.sh gets OpenBao the same way the platform does (#2380)."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEV_UP = ROOT / "scripts" / "dev-up.sh"


def script() -> str:
    lines = DEV_UP.read_text().replace("\\\n", " ").splitlines()
    return "\n".join(line for line in lines if not line.lstrip().startswith("#")) + "\n"


def test_openbao_steps_run_in_order_after_the_monitoring_crds() -> None:
    text = script()
    order = [
        "helm upgrade --install kube-prometheus-stack",  # ServiceMonitor CRD for External Secrets
        "/bootstrap-secrets.sh",  # unseal key before OpenBao starts
        "openbao/openbao-application",
        "external-secrets/external-secrets-operator-application",
        "openbao-secrets/openbao-secrets-application",
        "/store-secrets.sh",
    ]
    positions = [text.index(item) for item in order]
    assert positions == sorted(positions)


def test_the_platform_manifests_are_applied_not_copied() -> None:
    # ADR-040: one place per version.
    text = script()
    assert 'kubectl apply -f "${SCRIPT_DIR}/../platform/apps/${app}.yaml"' in text
    assert "targetRevision: 0.30" not in text


def test_the_tools_the_secret_scripts_need_are_checked() -> None:
    line = next(line for line in script().splitlines() if line.startswith("for cmd in "))
    assert {"jq", "openssl"} <= set(line.replace(";", " ").split())


def test_no_vault_helm_repo_remains() -> None:
    assert "hashicorp" not in DEV_UP.read_text()
