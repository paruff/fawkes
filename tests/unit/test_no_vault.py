"""HashiCorp Vault is gone; OpenBao replaces it (ADR-037, #2380)."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_vault_manifests_are_deleted() -> None:
    assert not (ROOT / "platform" / "apps" / "vault").exists()
    assert not (ROOT / "platform" / "apps" / "vault-csi-driver").exists()


def test_nothing_installs_or_updates_vault() -> None:
    assert "VAULT" not in (ROOT / "scripts" / "dev-up.sh").read_text()
    assert "helm.releases.hashicorp.com" not in (ROOT / "renovate.json").read_text()


def test_no_vault_agent_injection_is_requested() -> None:
    # OpenBao runs without an agent injector (ADR-037).
    hits = [p for p in (ROOT / "platform").rglob("*.yaml") if "vault.hashicorp.com/agent-inject" in p.read_text()]
    assert hits == [] or all("apps-deferred" in str(p) for p in hits), hits


def test_no_policy_writes_vault_annotations() -> None:
    # Nothing reads vault.hashicorp.com/* (no injector, #2723), so no policy should add them to pods or accounts.
    # Matches an annotation key such as `vault.hashicorp.com/role:`, not a URL.
    key = re.compile(r"vault\.hashicorp\.com/[\w.-]+\)?:")
    hits = [p.name for p in (ROOT / "platform" / "policies").rglob("*.yaml") if key.search(p.read_text())]
    assert hits == [], hits


def test_no_policy_exempts_a_vault_namespace() -> None:
    # OpenBao runs in `openbao` and nothing creates `vault`, so a `vault` entry in an exclude list
    # would only exempt a tenant namespace that happens to have that name.
    item = re.compile(r"^\s*-\s*['\"]?vault['\"]?\s*$", re.MULTILINE)
    hits = [p.name for p in (ROOT / "platform" / "policies").rglob("*.yaml") if item.search(p.read_text())]
    assert hits == [], hits
