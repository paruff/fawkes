"""One storage account holds the platform's Postgres and OpenBao backups, a container per cluster (#3486, D5).

The owner picked option 1 of #3486 question 5 on 2026-12-23: one new Azure storage account, reachable from the AKS
subnet and the LAN's public IP, with a container per cluster. Each cluster's ObjectStore (destination and credentials)
is created by that cluster's own setup, so the git-synced manifests stay the same on both clusters.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MODULE = ROOT / "infra" / "terraform" / "modules" / "azure" / "backup"
ROOT_MAIN = ROOT / "infra" / "azure" / "main.tf"


def _block(text: str, header: str) -> str:
    """The body of the first HCL block that starts with header, matched by brace depth."""
    start = text.index(header)
    depth = 0
    for i in range(text.index("{", start), len(text)):
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        if depth == 0:
            return text[start : i + 1]
    raise AssertionError(f"unclosed block {header}")


def _module_tf() -> str:
    return (MODULE / "main.tf").read_text()


def test_platform_backups_account_denies_all_but_aks_and_the_lan() -> None:
    account = _block(_module_tf(), 'resource "azurerm_storage_account" "platform_backups"')
    rules = _block(account, "network_rules")
    assert 'default_action             = "Deny"' in rules or re.search(r'default_action\s*=\s*"Deny"', rules)
    assert re.search(r"virtual_network_subnet_ids\s*=\s*\[var\.staging_subnet_id\]", rules)
    assert re.search(r"ip_rules\s*=\s*var\.backup_allowed_ips", rules)
    assert re.search(r"allow_nested_items_to_be_public\s*=\s*false", account)
    assert re.search(r'min_tls_version\s*=\s*"TLS1_2"', account)


def test_one_private_container_per_cluster() -> None:
    tf = _module_tf()
    containers = re.findall(r'resource "azurerm_storage_container" "platform_backups_(\w+)"', tf)
    assert sorted(containers) == ["aks", "k3s_lan"]
    for name, container in (("aks", "aks"), ("k3s_lan", "k3s-lan")):
        block = _block(tf, f'resource "azurerm_storage_container" "platform_backups_{name}"')
        assert f'name                  = "{container}"' in block or re.search(rf'name\s*=\s*"{container}"', block)
        assert re.search(r'container_access_type\s*=\s*"private"', block)
        assert "azurerm_storage_account.platform_backups.id" in block


def test_allowed_ips_are_a_required_input_with_bare_addresses() -> None:
    variables = (MODULE / "variables.tf").read_text()
    block = _block(variables, 'variable "backup_allowed_ips"')
    assert "default" not in block
    # Azure storage ip_rules refuse /31 and /32 ranges, so single addresses go in bare.
    assert "validation" in block and "/3" in block


def test_root_passes_the_runner_address_as_the_lan_ip() -> None:
    """The AKS plan and apply run on the self-hosted runner on the LAN, so its public address is the LAN's."""
    module = _block(ROOT_MAIN.read_text(), 'module "backup"')
    assert re.search(r"backup_allowed_ips\s*=\s*\[chomp\(data\.http\.my_ip\.response_body\)\]", module)


def test_no_account_key_leaves_terraform() -> None:
    outputs = (MODULE / "outputs.tf").read_text() + _module_tf()
    assert "primary_access_key" not in outputs
    assert "primary_connection_string" not in outputs


def test_infrastructure_encryption_is_on() -> None:
    """Owner's #3559 question 1 pick: a second layer of encryption at rest (Trivy AZU-0061)."""
    account = _block(_module_tf(), 'resource "azurerm_storage_account" "platform_backups"')
    assert re.search(r"infrastructure_encryption_enabled\s*=\s*true", account)


def test_accepted_findings_are_named_with_their_reason() -> None:
    """Customer-managed keys (AZU-0060) and geo-redundancy (AZU-0058) are accepted, each ignore just above the account."""
    tf = _module_tf()
    head = tf[: tf.index('resource "azurerm_storage_account" "platform_backups"')].rsplit("\n\n", 1)[-1]
    assert "#trivy:ignore:AVD-AZU-0060" in head
    assert "#trivy:ignore:AVD-AZU-0058" in head
    assert "#3559 question 1" in head


def test_blob_logging_finding_is_accepted_with_its_reason() -> None:
    """Storage logging (AZU-0057) is accepted for now (#3559 question 2), just above the account."""
    tf = _module_tf()
    head = tf[: tf.index('resource "azurerm_storage_account" "platform_backups"')].rsplit("\n\n", 1)[-1]
    assert "#trivy:ignore:AVD-AZU-0057" in head
    assert "#3559 question 2" in head
