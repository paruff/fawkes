"""Regression tests for the Data API Hasura permissions (audit 2026-12-18)."""

from pathlib import Path

import yaml


def test_no_anonymous_permissions() -> None:
    entries = [
        e
        for doc in yaml.safe_load_all(Path("services/data-api/rbac/permissions.yaml").read_text())
        for e in (doc if isinstance(doc, list) else [doc])
        if isinstance(e, dict)
    ]
    anonymous = [e for e in entries if e.get("role") == "anonymous"]
    assert anonymous == [], f"anonymous access granted on: {[e['table']['name'] for e in anonymous]}"
