"""infra/azure creates nothing unused, and does not claim backups it does not make."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AZURE = ROOT / "infra" / "azure"


def _tf() -> str:
    return "\n".join(path.read_text() for path in sorted(AZURE.glob("*.tf")))


def test_no_second_state_storage_account() -> None:
    # State lives in the account named in backend.tf, which this module does not manage.
    assert 'resource "azurerm_storage_account" "terraform_state"' not in _tf()
    assert "primary_access_key" not in _tf()


def test_backup_alert_email_must_be_given() -> None:
    match = re.search(r'variable "backup_alert_email" \{.*?\n\}', _tf(), re.DOTALL)
    assert match, "backup_alert_email is not declared"
    block = match.group(0)
    assert "default" not in block
    assert "validation" in block


def test_docs_say_nothing_is_backed_up() -> None:
    readme = (ROOT / "platform" / "apps" / "storage" / "README.md").read_text()
    assert "Nothing is backed up" in readme
    assert "Automatic backup for all tagged persistent volumes" not in readme
