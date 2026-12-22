"""An adopter builds AKS and Argo CD from a release tag, not from a fork or a local path (ADR-044, #2353).

`examples/adopter/` holds the two Terraform roots an adopter copies into their own infra repo and
renames from `main.tf.example` to `main.tf`. They are not `.tf` here because they pin the next release,
which does not exist yet, so the repo's own `terraform init` hooks could not run on them.
Both call Fawkes modules at one `?ref=vX.Y.Z`. Setting FAWKES_TF_VALIDATE=1 also runs a real
`terraform init -backend=false && validate` against this tree's modules; FAWKES_TF_VALIDATE=tag
validates against the modules fetched from the pinned tag instead.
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
# Provider addresses (namespace/name) and public registry modules (namespace/name/provider) are not
# Fawkes modules; Terraform pins those with `version`, so the release-tag check skips them.
REGISTRY = re.compile(r"^[\w-]+/[\w-]+(/[\w-]+)?$")


def _text(name: str) -> str:
    return (EXAMPLE / name / "main.tf.example").read_text()


@pytest.mark.parametrize("name", ROOTS)
def test_root_exists(name: str) -> None:
    assert (EXAMPLE / name / "main.tf.example").is_file()


@pytest.mark.parametrize("name", ROOTS)
def test_every_fawkes_module_is_pinned_to_a_release_tag(name: str) -> None:
    sources = [s for s in SOURCE.findall(_text(name)) if not REGISTRY.match(s)]
    assert sources, "the root must call at least one Fawkes module"
    for source in sources:
        assert PINNED.match(source), f"{name}: {source} is not git::...fawkes.git//infra/terraform/...?ref=vX.Y.Z"


def test_both_roots_use_one_release() -> None:
    refs = {m.group(1) for n in ROOTS for s in SOURCE.findall(_text(n)) if (m := PINNED.match(s))}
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


def _validate(name: str, tmp_path: Path, *, local_modules: bool) -> None:
    work = tmp_path / name
    shutil.copytree(EXAMPLE / name, work, ignore=shutil.ignore_patterns(".terraform*"))
    main = work / "main.tf"
    (work / "main.tf.example").rename(main)  # adopters rename it the same way on copy
    if local_modules:  # swap the pinned git sources for this working tree's modules
        main.write_text(
            re.sub(
                r'"git::https://github\.com/paruff/fawkes\.git//([^"?]+)\?ref=v[\d.]+"',
                lambda m: f'"{ROOT / m.group(1)}"',
                main.read_text(),
            )
        )
    for step in (["init", "-backend=false", "-input=false"], ["validate"]):
        done = subprocess.run(["terraform", f"-chdir={work}", *step], check=False, capture_output=True, text=True)
        assert done.returncode == 0, f"terraform {step[0]}:\n{done.stdout}\n{done.stderr}"


@pytest.mark.skipif(not os.environ.get("FAWKES_TF_VALIDATE"), reason="set FAWKES_TF_VALIDATE=1 (needs network)")
@pytest.mark.skipif(shutil.which("terraform") is None, reason="terraform not installed")
@pytest.mark.parametrize("name", ROOTS)
def test_terraform_validates_against_this_trees_modules(name: str, tmp_path: Path) -> None:
    """The inputs and outputs the roots use exist on main's modules."""
    _validate(name, tmp_path, local_modules=True)


@pytest.mark.skipif(os.environ.get("FAWKES_TF_VALIDATE") != "tag", reason="set FAWKES_TF_VALIDATE=tag (needs network)")
@pytest.mark.skipif(shutil.which("terraform") is None, reason="terraform not installed")
@pytest.mark.parametrize("name", ROOTS)
def test_terraform_validates_against_the_tagged_modules(name: str, tmp_path: Path) -> None:
    """Run after each release: the pinned tag must accept what the roots pass it."""
    _validate(name, tmp_path, local_modules=False)


def _azurerm_pin(text: str) -> str | None:
    found = re.search(r'source\s*=\s*"hashicorp/azurerm"\s*\n\s*version\s*=\s*"(\d+\.\d+\.\d+)"', text)
    return found.group(1) if found else None


def test_azurerm_pin_matches_the_modules_it_calls() -> None:
    """Two exact azurerm pins that differ leave `terraform init` with no version to pick (run 51045799197, v0.3.170)."""
    modules = ROOT / "infra/terraform/modules/azure"
    pinned = {m.parent.name: _azurerm_pin(m.read_text()) for m in modules.glob("*/main.tf")}
    pinned = {name: pin for name, pin in pinned.items() if pin}
    assert pinned, "no module pins azurerm"
    assert len(set(pinned.values())) == 1, f"modules disagree: {pinned}"
    assert _azurerm_pin(_text("aks")) == next(iter(pinned.values()))
