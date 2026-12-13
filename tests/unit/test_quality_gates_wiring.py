"""Quality gates are enforced by the golden-path pipeline and documented where developers look.

Replaces tests/bdd/features/security-quality-gates.feature (23 scenarios). Only checks that can fail are kept;
the old steps with empty bodies ("the build log must contain ...", "the pipeline must continue ...") asserted
nothing and are dropped. Secret-scan stage wiring is in test_pipeline_scans_for_secrets.py and the gitleaks
config behaviour in test_gitleaks_config.py.
"""

import re
from functools import cache
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
PIPELINE = REPO_ROOT / "platform/apps/tekton/golden-path-pipeline.yaml"
DOC = REPO_ROOT / "docs/how-to/security/quality-gates-configuration.md"


@cache
def _tasks() -> dict:
    pipeline = next(d for d in yaml.safe_load_all(PIPELINE.read_text()) if d and d["kind"] == "Pipeline")
    return {t["name"]: t for t in pipeline["spec"]["tasks"]}


def _script(task: str, step: str) -> str:
    return next(s for s in _tasks()[task]["taskSpec"]["steps"] if s["name"] == step)["script"]


@cache
def _doc() -> str:
    return DOC.read_text(encoding="utf-8")


def _section(heading: str) -> str:
    """Body of the markdown section under `heading` (any level) up to the next heading of the same or higher level."""
    match = re.search(rf"^(#+) {re.escape(heading)}\s*$", _doc(), re.MULTILINE)
    assert match, f"doc has no heading {heading!r}"
    rest = _doc()[match.end() :]
    end = re.search(rf"^#{{1,{len(match.group(1))}}} ", rest, re.MULTILINE)
    return rest[: end.start()] if end else rest


# --- pipeline enforcement ---------------------------------------------------------------------------------


def test_sonarqube_waits_for_the_quality_gate() -> None:
    """Without qualitygate.wait the scanner exits 0 on a failed gate and the build carries on."""
    assert "-Dsonar.qualitygate.wait=true" in _script("sonar-scan", "sonar-scan")


def test_image_is_not_built_until_sonarqube_passes() -> None:
    assert "sonar-scan" in _tasks()["build-and-push"]["runAfter"]


def test_trivy_fails_the_run_on_critical_and_high() -> None:
    script = _script("scan-image", "trivy-scan")
    assert "--severity CRITICAL,HIGH" in script
    assert "--exit-code 1" in script
    assert "|| true" not in script


def test_trivy_step_has_a_timeout() -> None:
    steps = {s["name"]: s for s in _tasks()["scan-image"]["taskSpec"]["steps"]}
    assert steps["trivy-scan"]["timeout"]  # a stalled scan would otherwise hang the PipelineRun


def test_trivy_scans_the_image_that_was_built_and_gates_signing() -> None:
    assert _tasks()["scan-image"]["runAfter"] == ["build-and-push"]
    assert "@$(tasks.build-and-push.results.digest)" in _tasks()["scan-image"]["params"][0]["value"]
    assert "scan-image" in _tasks()["sign-and-sbom"]["runAfter"]


def test_trivy_ignores_only_unfixed_findings() -> None:
    """Medium and low never block (they are outside the severity filter); unfixed ones are reported, not blocking."""
    assert "--ignore-unfixed" in _script("scan-image", "trivy-scan")
    assert "MEDIUM" not in _script("scan-image", "trivy-scan")


def test_gitleaks_allowlists_test_fixtures_only_by_path() -> None:
    assert "'''^tests/.*'''" in (REPO_ROOT / ".gitleaks.toml").read_text()


# --- documentation ----------------------------------------------------------------------------------------


def test_documented_sonarqube_gate_has_the_enforced_conditions() -> None:
    rows = {
        m.group(1).strip()
        for m in re.finditer(r"^\| ([^|]+?)\s*\|", _section("Default Quality Gate Thresholds"), re.MULTILINE)
    }
    assert {
        "New Bugs",
        "New Vulnerabilities",
        "New Security Hotspots Reviewed",
        "New Code Coverage",
        "New Duplicated Lines (%)",
    } <= rows


def test_documented_trivy_threshold_matches_the_pipeline() -> None:
    assert "CRITICAL" in _section("Default Severity Thresholds") and "HIGH" in _section("Default Severity Thresholds")


@pytest.mark.parametrize("gate", ["Secrets Scan", "SonarQube", "Quality Gate", "Trivy"])
def test_multi_gate_flow_documents_each_gate(gate: str) -> None:
    assert gate.lower() in _section("Multi-Gate Enforcement Strategy").lower()


@pytest.mark.parametrize(
    ("heading", "needles"),
    [
        (
            "Override Process for SonarQube",
            ["Tech Lead", "Security Team", "exclusions", "exception documentation template"],
        ),
        ("Override Process for Trivy", ["SECURITY.md", "Security Team", "--ignore-unfixed", "review date"]),
        ("Override Process for Secrets Scanning", [".gitleaks.toml", "allowlist"]),
    ],
)
def test_override_processes_state_the_approval_and_the_mechanism(heading: str, needles: list[str]) -> None:
    section = _section(heading).lower()
    missing = [n for n in needles if n.lower() not in section]
    assert not missing, f"{heading!r} does not mention {missing}"


@pytest.mark.parametrize(
    ("language", "coverage_report"),
    [("`python`", "coverage.xml"), ("`java`", "jacoco.xml")],
)
def test_each_language_the_pipeline_tests_names_its_coverage_report(language: str, coverage_report: str) -> None:
    section = _section("Language-Specific Examples").lower()
    assert language in section, f"the language table does not list {language}"
    assert coverage_report in section, f"the language table does not name {coverage_report}"


def test_doc_says_other_languages_are_unsupported_today() -> None:
    """The sonar-scan task exits on any language but python and java, so the doc must not suggest otherwise."""
    assert "unsupported language" in _section("Language-Specific Examples").lower()


@pytest.mark.parametrize("heading", ["DO ✅", "DON'T ❌", "Getting Help", "Common Failure Scenarios and Remediation"])
def test_doc_has_the_sections_developers_are_sent_to(heading: str) -> None:
    assert _section(heading).strip(), f"{heading!r} is empty"
