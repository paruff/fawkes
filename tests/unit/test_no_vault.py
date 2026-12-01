"""HashiCorp Vault is gone; OpenBao replaces it (ADR-037, #2380)."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_vault_manifests_are_deleted() -> None:
    assert not (ROOT / "platform" / "apps" / "vault").exists()
    assert not (ROOT / "platform" / "apps" / "vault-csi-driver").exists()


def test_nothing_installs_or_updates_vault() -> None:
    assert "VAULT" not in (ROOT / "scripts" / "dev-up.sh").read_text()
    assert "helm.releases.hashicorp.com" not in (ROOT / "renovate.json").read_text()
