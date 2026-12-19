"""Regression tests for the OpenBao ArgoCD Application (audit 2026-12-18)."""

from pathlib import Path

import yaml


def test_openbao_prune_disabled() -> None:
    app = yaml.safe_load(Path("platform/apps/openbao/openbao-application.yaml").read_text())
    automated = app["spec"]["syncPolicy"]["automated"]
    assert automated["prune"] is False
    assert automated["selfHeal"] is True
