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


# --- accepted findings ------------------------------------------------------------------------------------


def _accepted_findings() -> list[dict]:
    """The `.trivyignore.yaml` that the trivy-scan step writes from its heredoc."""
    script = _script("scan-image", "trivy-scan")
    match = re.search(r"<<'IGNORE'\n(.*?)\n\s*IGNORE\n", script, re.DOTALL)
    assert match, "trivy-scan writes no ignore list"
    return yaml.safe_load(match.group(1))["vulnerabilities"]


def test_trivy_reads_the_ignore_list_it_writes() -> None:
    script = _script("scan-image", "trivy-scan")
    path = re.search(r"cat > (\S+\.yaml) <<'IGNORE'", script)
    assert path, "the ignore list must be a .yaml file, or Trivy reads it as the plain format"
    assert f"--ignorefile {path.group(1)}" in script


def test_every_accepted_finding_names_one_package_version_and_expires() -> None:
    """An entry without a PURL would hide the CVE in every package; one without a date would never be reviewed."""
    for finding in _accepted_findings():
        assert re.fullmatch(r"CVE-\d{4}-\d+|GHSA(-[0-9a-z]{4}){3}", finding["id"])
        assert finding["purls"] and all(re.fullmatch(r"pkg:[a-z]+/[^@]+@[\w.\-]+", p) for p in finding["purls"])
        assert str(finding["expired_at"])  # Trivy drops the entry from this date on
        assert finding["statement"].strip()


def test_setuptools_bundled_in_pip_is_accepted_until_the_end_of_march() -> None:
    """pip vendors only pkg_resources from setuptools 70.3.0; the CVE is in package_index, which it leaves out (#3220)."""
    found = {f["id"]: f for f in _accepted_findings()}
    assert found["CVE-2025-47273"]["purls"] == ["pkg:pypi/setuptools@70.3.0"]
    assert str(found["CVE-2025-47273"]["expired_at"]) == "2027-03-31"


NPM_TAR_CVES = [
    "CVE-2026-140118", "CVE-2026-140119", "CVE-2026-140229", "CVE-2026-140230",
    "CVE-2026-140231", "CVE-2026-140234", "CVE-2026-140235", "CVE-2026-140236",
    "CVE-2026-140238", "CVE-2026-140239", "CVE-2026-140240", "CVE-2026-140241",
    "CVE-2026-140242", "CVE-2026-140244", "CVE-2026-140245", "CVE-2026-140246",
    "CVE-2026-140247", "CVE-2026-140248", "CVE-2026-140249", "CVE-2026-140250",
    "CVE-2026-140251", "CVE-2026-140252",
]  # fmt: skip


def test_tar_bundled_in_npm_is_accepted_until_the_end_of_january() -> None:
    """npm ships tar 7.5.22 inside Node.js; the app starts with node, so npm runs only at build time (#3220)."""
    found = {f["id"]: f for f in _accepted_findings()}
    for cve in NPM_TAR_CVES:
        assert found[cve]["purls"] == ["pkg:npm/tar@7.5.22"], cve
        assert str(found[cve]["expired_at"]) == "2027-01-31", cve


def test_x_net_in_the_npm_install_link_helper_is_accepted_until_the_end_of_january() -> None:
    """Paketo npm-install 2.4.1 builds its exec.d link helper with golang.org/x/net v0.63.0 (#3220).

    Trivy keeps the Go module's leading v in the PURL version.
    """
    found = {f["id"]: f for f in _accepted_findings()}
    for cve in ("CVE-2026-97044", "CVE-2026-97047"):
        assert found[cve]["purls"] == ["pkg:golang/golang.org/x/net@v0.63.0"], cve
        assert str(found[cve]["expired_at"]) == "2027-01-31", cve


def _accepted_rows() -> list[list[str]]:
    """Table rows of the one acceptance list, which scripts/aks-image-findings.sh reads too."""
    text = (REPO_ROOT / "docs" / "reference" / "accepted-image-findings.md").read_text(encoding="utf-8")
    return [[c.strip() for c in line.strip("|").split("|")] for line in text.splitlines() if line.startswith("| `")]


def test_the_pipeline_and_the_acceptance_list_agree() -> None:
    """Same finding, package version and date in both, or one scan passes what the other fails (AC-BETA-06)."""
    pipeline = {
        (f["id"], re.sub(r"^pkg:[a-z]+/", "", purl), str(f["expired_at"]))
        for f in _accepted_findings()
        for purl in f["purls"]
    }
    listed = {(row[1], row[2], row[4]) for row in _accepted_rows() if ":" not in row[0]}
    assert listed == pipeline


def test_security_md_points_at_the_list_and_holds_no_second_copy() -> None:
    security = (REPO_ROOT / "SECURITY.md").read_text(encoding="utf-8")
    section = security.split("## Accepted container findings", 1)[1].split("\n## ", 1)[0]
    assert "docs/reference/accepted-image-findings.md" in section
    assert "CVE-" not in section
