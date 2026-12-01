"""The golden-path workload is an Argo Rollout, so validate scripts must not read it as a Deployment (#2302)."""

from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"


def test_validate_scripts_do_not_get_deployment_python_fawkes_path() -> None:
    hits = [
        f"{p.name}:{n}"
        for p in sorted(SCRIPTS.glob("validate-golden-path-*.sh"))
        for n, line in enumerate(p.read_text().splitlines(), 1)
        if "get deployment python-fawkes-path" in line
    ]
    assert not hits, f"on AKS this is a Rollout; `kubectl get deployment` finds nothing: {hits}"
