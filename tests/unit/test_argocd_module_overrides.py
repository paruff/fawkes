"""The Argo CD module takes per-environment values on top of the local-dev base (#2190).

AGENTS.md puts environment values in overrides, not the base values.yaml. The AKS release
needs its own host, TLS and SSO, so the module must accept extra values files.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MODULE = ROOT / "infra/terraform/argocd"


def test_module_declares_extra_values_files_with_description() -> None:
    """The variable exists, is a list of strings, defaults to none, and is described."""
    text = (MODULE / "variables.tf").read_text()
    block = re.search(r'variable "extra_values_files" \{(.*?)\n\}', text, re.DOTALL)
    assert block, "variables.tf must declare extra_values_files"
    body = block.group(1)
    assert "description" in body
    assert "list(string)" in body
    assert re.search(r"default\s*=\s*\[\]", body)


def test_helm_release_appends_extra_values_after_the_base() -> None:
    """Later values win in Helm, so the overrides must come after values.yaml."""
    text = (MODULE / "main.tf").read_text()
    match = re.search(r"values\s*=\s*(.*?)\n\s*timeout", text, re.DOTALL)
    assert match, "helm_release must set values"
    expr = match.group(1)
    assert "values.yaml" in expr
    assert "extra_values_files" in expr
    assert expr.index("values.yaml") < expr.index("extra_values_files")
