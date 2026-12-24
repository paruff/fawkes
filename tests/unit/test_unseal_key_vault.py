"""Each cluster's OpenBao unseal key has an off-cluster copy in an Azure Key Vault (#3486 D6).

The owner picked option 1 of #3486 question 7 on 2026-12-23: a Key Vault secret per cluster, written by
hand once and readable only by the owner, so the backups and the key are never in one place. No cluster
reads the vault: the copy is restored by hand.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VAULT_TF = ROOT / "infra" / "terraform" / "modules" / "azure" / "backup" / "keyvault.tf"
ROOT_MAIN = ROOT / "infra" / "azure" / "main.tf"
RUNBOOK = ROOT / "docs" / "runbooks" / "epic-1-platform-operations.md"


def _block(text: str, header: str) -> str:
    start = text.index(header)
    depth = 0
    for i in range(text.index("{", start), len(text)):
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        if depth == 0:
            return text[start : i + 1]
    raise AssertionError(f"unclosed block {header}")


def test_vault_uses_rbac_purge_protection_and_denies_by_default() -> None:
    vault = _block(VAULT_TF.read_text(), 'resource "azurerm_key_vault" "unseal_keys"')
    assert re.search(r"rbac_authorization_enabled\s*=\s*true", vault)
    assert re.search(r"purge_protection_enabled\s*=\s*true", vault)
    acls = _block(vault, "network_acls")
    assert re.search(r'default_action\s*=\s*"Deny"', acls)
    assert re.search(r'bypass\s*=\s*"None"', acls)
    assert re.search(r"ip_rules\s*=\s*var\.key_vault_allowed_ips", acls)


def test_terraform_grants_no_one_the_secrets_and_writes_no_secret() -> None:
    """The owner gives themselves a data-plane role by hand; Terraform never holds the key."""
    tf = VAULT_TF.read_text()
    assert "azurerm_role_assignment" not in tf
    assert "azurerm_key_vault_secret" not in tf


def test_root_passes_the_lan_address() -> None:
    module = _block(ROOT_MAIN.read_text(), 'module "backup"')
    assert re.search(r"key_vault_allowed_ips\s*=\s*\[chomp\(data\.http\.my_ip\.response_body\)\]", module)


def test_runbook_copies_and_restores_each_clusters_key() -> None:
    text = RUNBOOK.read_text()
    for name in ("openbao-unseal-key-aks", "openbao-unseal-key-k3s-lan"):
        assert name in text
    assert "az keyvault secret set" in text
    assert "az keyvault secret show" in text
