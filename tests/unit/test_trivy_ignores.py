"""Trivy ignores are scoped to the file they accept, never repo-wide (#3644 question 1)."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]


def _ignores():
    return yaml.safe_load((ROOT / ".trivyignore.yaml").read_text())


def test_trivy_config_reads_the_yaml_ignore_file():
    assert yaml.safe_load((ROOT / "trivy.yaml").read_text())["ignorefile"] == ".trivyignore.yaml"


def test_every_ignore_names_its_paths_and_a_reason():
    for entry in _ignores()["misconfigurations"]:
        assert entry["paths"], f"{entry['id']} would apply to the whole repo"
        assert all(not p.startswith("/") and "*" not in p for p in entry["paths"]), entry["id"]
        assert entry["statement"].startswith("Accepted (owner,"), entry["id"]


def test_openbao_backup_findings_are_accepted():
    accepted = {(e["id"], p) for e in _ignores()["misconfigurations"] for p in e["paths"]}
    path = "platform/apps/openbao-secrets/openbao-backup.yaml"
    assert ("KSV-0048", path) in accepted
    assert ("KSV-0125", path) in accepted


def test_the_verifier_secret_reads_are_accepted_for_those_files_only():
    entries = [e for e in _ignores()["misconfigurations"] if e["id"] == "KSV-0113"]
    assert sorted(p for e in entries for p in e["paths"]) == [
        "docs/runbooks/golden-path-verifier/dex-test-users-rbac.yaml",
        "docs/runbooks/golden-path-verifier/portforward-rbac.yaml",
    ]
