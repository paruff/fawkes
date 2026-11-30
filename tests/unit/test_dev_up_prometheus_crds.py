"""Helm never upgrades CRDs, so dev-up.sh applies the chart's own before upgrading (#1735)."""

from pathlib import Path

DEV_UP = Path(__file__).resolve().parents[2] / "scripts/dev-up.sh"


def test_crds_are_applied_at_the_pinned_version_before_the_upgrade() -> None:
    lines = DEV_UP.read_text().replace("\\\n", " ").splitlines()
    script = "\n".join(line for line in lines if not line.lstrip().startswith("#")) + "\n"
    crds = script.index("helm show crds prometheus-community/kube-prometheus-stack")
    line = script[crds : script.index("\n", crds)]
    assert '--version "${PROMETHEUS_CHART_VERSION}"' in line
    assert "kubectl apply --server-side --force-conflicts" in line
    assert crds < script.index("helm upgrade --install kube-prometheus-stack")
