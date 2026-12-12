"""An adopter builds AKS and Argo CD from a release tag, not from a fork or a local path (ADR-044, #2353).

`examples/adopter/` holds the two Terraform roots an adopter copies into their own infra repo.
Both call Fawkes modules at one `?ref=vX.Y.Z`. Setting FAWKES_TF_VALIDATE=1 also runs a real
`terraform init -backend=false && validate`, which fetches the modules from that tag.
"""

import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
EXAMPLE = ROOT / "infra/terraform/modules/azure/examples/adopter"
ROOTS = ["aks", "argocd"]
SOURCE = re.compile(r'source\s*=\s*"([^"]+)"')
PINNED = re.compile(r"^git::https://github\.com/paruff/fawkes\.git//infra/terraform/[\w/.-]+\?ref=(v\d+\.\d+\.\d+)$")


def _text(name: str) -> str:
    return (EXAMPLE / name / "main.tf").read_text()


@pytest.mark.parametrize("name", ROOTS)
def test_root_exists(name: str) -> None:
    assert (EXAMPLE / name / "main.tf").is_file()


@pytest.mark.parametrize("name", ROOTS)
def test_every_fawkes_module_is_pinned_to_a_release_tag(name: str) -> None:
    sources = [s for s in SOURCE.findall(_text(name)) if "hashicorp/" not in s]
    assert sources, "the root must call at least one Fawkes module"
    for source in sources:
        assert PINNED.match(source), f"{name}: {source} is not git::...fawkes.git//infra/terraform/...?ref=vX.Y.Z"


def test_both_roots_use_one_release() -> None:
    refs = {PINNED.match(s).group(1) for n in ROOTS for s in SOURCE.findall(_text(n)) if PINNED.match(s)}
    assert len(refs) == 1, f"the roots pin different releases: {sorted(refs)}"


@pytest.mark.parametrize("name", ROOTS)
def test_every_variable_has_a_description(name: str) -> None:
    text = _text(name)
    blocks = re.findall(r'variable\s+"[^"]+"\s*\{(.*?)\n\}', text, flags=re.DOTALL)
    assert blocks, f"{name} declares no variables"
    for block in blocks:
        assert "description" in block, f"{name}: a variable has no description"


@pytest.mark.parametrize("name", ROOTS)
def test_no_ids_or_credentials_are_committed(name: str) -> None:
    text = _text(name)
    assert not re.search(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", text), (
        "a subscription or tenant ID"
    )
    assert "client_secret" not in text


def test_argocd_root_installs_from_the_aks_kubeconfig_it_is_given() -> None:
    assert 'variable "kubeconfig_path"' in _text("argocd")


@pytest.mark.skipif(not os.environ.get("FAWKES_TF_VALIDATE"), reason="set FAWKES_TF_VALIDATE=1 (needs network)")
@pytest.mark.skipif(shutil.which("terraform") is None, reason="terraform not installed")
@pytest.mark.parametrize("name", ROOTS)
def test_terraform_validates_against_the_tagged_modules(name: str, tmp_path: Path) -> None:
    work = tmp_path / name
    shutil.copytree(EXAMPLE / name, work)
    for step in (["init", "-backend=false", "-input=false"], ["validate"]):
        done = subprocess.run(["terraform", f"-chdir={work}", *step], check=False, capture_output=True, text=True)
        assert done.returncode == 0, f"terraform {step[0]}:\n{done.stdout}\n{done.stderr}"
