"""Security-plane wiring: SBOM, signing, scanning and policy files are in place and say what the platform relies on.

Replaces the four tests/bdd/features/security-plane-*.feature files. Only the checks that could fail are kept;
the old steps that asserted nothing (empty bodies such as "the deployment should be blocked") are dropped, not
ported. Behaviour of the scan itself is tested in uFawkesPipe; of the policies, see "Not covered" in
docs/ai-sdlc/security-plane-wiring-tests/plan.md.
"""

import re
from functools import cache
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
WORKFLOWS = REPO_ROOT / ".github" / "workflows"
POLICIES = REPO_ROOT / ".security-plane" / "policies"
PIPE_SCAN = "ufawkes/ufawkespipe/.github/workflows/reusable-security-scanning.yml@"


def _text(relative: str) -> str:
    path = REPO_ROOT / relative
    assert path.exists(), f"missing repository file: {relative}"
    return path.read_text(encoding="utf-8")


@cache
def _scan_callers() -> tuple[tuple[str, dict], ...]:
    """(job, inputs) for every job that calls uFawkesPipe's reusable security scan."""
    callers = []
    for workflow in sorted(WORKFLOWS.glob("*.y*ml")):
        for name, job in (yaml.safe_load(workflow.read_text(encoding="utf-8")).get("jobs") or {}).items():
            uses = str(job.get("uses", ""))
            if uses.lower().startswith(PIPE_SCAN):
                callers.append((f"{workflow.name}:{name}", uses, job.get("with") or {}))
    return tuple((where, {"uses": uses, **inputs}) for where, uses, inputs in callers)


def test_security_plane_docs_exist() -> None:
    assert (REPO_ROOT / "docs" / "security-plane" / "index.md").exists()


# --- SBOM -------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("needle", ["cyclonedx-json", "spdx-json", "syft packages", "actions/upload-artifact"])
def test_sbom_workflow_supports(needle: str) -> None:
    assert needle in _text(".github/workflows/reusable-sbom-generation.yml")


def test_sbom_workflow_defaults_to_cyclonedx_and_keeps_artifacts_90_days() -> None:
    inputs = yaml.safe_load(_text(".github/workflows/reusable-sbom-generation.yml"))[True]["workflow_call"]["inputs"]
    assert next(v for k, v in inputs.items() if "format" in k)["default"] == "cyclonedx-json"
    assert "retention-days: 90" in _text(".github/workflows/reusable-sbom-generation.yml")


def test_sbom_workflow_validates_the_output() -> None:
    assert "Validate SBOM" in _text(".github/workflows/reusable-sbom-generation.yml")


# --- signing ----------------------------------------------------------------------------------------------


def test_images_are_signed_keyless() -> None:
    signing = _text(".github/workflows/reusable-image-signing.yml")
    assert "cosign sign --yes" in signing
    assert "id-token: write" in signing  # OIDC token for keyless signing


def test_signing_attests_an_sbom() -> None:
    assert "cyclonedx-json" in _text(".github/workflows/reusable-image-signing.yml")


# --- scanning ---------------------------------------------------------------------------------------------


def test_some_workflow_calls_the_shared_scan() -> None:
    assert _scan_callers(), "no workflow calls uFawkesPipe's reusable security scan"


@pytest.mark.parametrize("caller", [c for c in _scan_callers()], ids=lambda c: c[0])
def test_scan_caller_pins_a_sha_and_states_the_gate(caller: tuple[str, dict]) -> None:
    where, inputs = caller
    assert re.fullmatch(r"[0-9a-f]{40}", inputs["uses"].split("@", 1)[1]), f"{where} must pin the scan by SHA"
    assert {"severity-threshold", "fail-on-critical"} <= inputs.keys(), f"{where} omits a gate input"


@pytest.mark.parametrize("kind", ["secrets", "vulnerabilities", "dependencies"])
def test_each_kind_of_scan_runs_somewhere(kind: str) -> None:
    """An omitted scan-type means "all" in the reusable."""
    assert any(i.get("scan-type", "all") in ("all", kind) for _, i in _scan_callers()), f"no caller runs {kind}"


def test_a_scan_blocks_on_critical() -> None:
    assert any(i["fail-on-critical"] is True and "CRITICAL" in str(i["severity-threshold"]) for _, i in _scan_callers())


def test_scan_results_reach_github_security() -> None:
    assert any(i.get("upload-sarif", True) is True for _, i in _scan_callers())


def test_scan_threshold_is_high_and_critical() -> None:
    assert any(i["severity-threshold"] == "CRITICAL,HIGH" for _, i in _scan_callers())


# --- policies ---------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "policy", ["dockerfile-security.rego", "supply-chain-security.rego", "kubernetes/kubernetes-security.rego"]
)
def test_policy_exists_and_declares_deny_rules(policy: str) -> None:
    source = (POLICIES / policy).read_text(encoding="utf-8")
    assert re.search(r"^\s*(deny|violation)\b", source, re.MULTILINE), f"{policy} has no deny/violation rule"
