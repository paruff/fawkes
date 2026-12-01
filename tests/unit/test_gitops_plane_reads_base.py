"""The gitops plane must read the manifest where python-fawkes-path-gitops keeps it: base/ (gitops#17)."""

from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "validate-golden-path-gitops.sh"


def test_gitops_manifest_path_defaults_to_base() -> None:
    line = next(ln for ln in SCRIPT.read_text().splitlines() if ln.startswith("GITOPS_MANIFEST_PATH="))
    assert "base/deployment.yaml" in line, f"gitops repo moved its manifest into base/, got: {line}"
