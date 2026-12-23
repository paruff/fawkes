"""scripts/aks-image-findings.sh lists deployed images and their high or critical findings (#3054, AC-BETA-06)."""

import json
import os
import re
import stat
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "aks-image-findings.sh"

FAKE_KUBECTL = """#!/bin/sh
# Records its arguments, then prints two pods' images, one repeated, one with an init container.
echo "$@" >> "$STUB_DIR/kubectl.args"
printf '%s\\n' "ghcr.io/a/clean:1" "ghcr.io/a/bad:2" "ghcr.io/a/clean:1" "ghcr.io/a/init:3"
"""

FAKE_TRIVY = """#!/bin/sh
# The last argument is the image. bad:2 has findings, broken:9 cannot be scanned.
echo "$@" >> "$STUB_DIR/trivy.args"
for last; do :; done
echo "$last" >> "$STUB_DIR/trivy.images"
case "$last" in
  *bad:2) cat "$STUB_DIR/bad.json" ;;
  *broken:9) echo "FATAL pull failed" >&2; exit 1 ;;
  *) echo '{"Results": []}' ;;
esac
"""

BAD = {
    "Results": [
        {
            "Vulnerabilities": [
                {"VulnerabilityID": "CVE-2026-0001", "Severity": "CRITICAL", "PkgName": "libfoo"},
                {"VulnerabilityID": "CVE-2026-0002", "Severity": "HIGH", "PkgName": "libbar"},
            ]
        }
    ]
}


def _stubs(tmp_path: Path, images: str | None = None) -> dict[str, str]:
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    for name, body in (("kubectl", FAKE_KUBECTL), ("trivy", FAKE_TRIVY)):
        path = bin_dir / name
        path.write_text(body)
        path.chmod(path.stat().st_mode | stat.S_IEXEC)
    (tmp_path / "bad.json").write_text(json.dumps(BAD))
    env = dict(os.environ)
    env["PATH"] = f"{bin_dir}:{env['PATH']}"
    env["STUB_DIR"] = str(tmp_path)
    return env


def _run(tmp_path: Path, *args: str, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["bash", str(SCRIPT), *args], env=env or _stubs(tmp_path), capture_output=True, text=True, check=False
    )


def test_script_exists_and_is_strict() -> None:
    assert SCRIPT.exists(), "scripts/aks-image-findings.sh is missing"
    assert "set -euo pipefail" in SCRIPT.read_text()


def test_reports_each_finding_and_fails(tmp_path: Path) -> None:
    result = _run(tmp_path)
    assert result.returncode == 1, result.stderr
    assert "ghcr.io/a/bad:2" in result.stdout
    assert "CVE-2026-0001" in result.stdout and "CRITICAL" in result.stdout
    assert "CVE-2026-0002" in result.stdout and "HIGH" in result.stdout


def test_scans_each_image_once_and_uses_the_given_context(tmp_path: Path) -> None:
    env = _stubs(tmp_path)
    _run(tmp_path, "--context", "some-ctx", env=env)
    scanned = (tmp_path / "trivy.images").read_text().split()
    assert sorted(scanned) == ["ghcr.io/a/bad:2", "ghcr.io/a/clean:1", "ghcr.io/a/init:3"]
    assert "--context some-ctx" in (tmp_path / "kubectl.args").read_text()


def test_clean_cluster_prints_nothing_per_image_and_passes(tmp_path: Path) -> None:
    env = _stubs(tmp_path)
    (tmp_path / "bad.json").write_text('{"Results": []}')
    result = _run(tmp_path, env=env)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "CVE-" not in result.stdout
    assert "3 images" in result.stdout


def test_an_unscannable_image_is_an_error_not_a_pass(tmp_path: Path) -> None:
    env = _stubs(tmp_path)
    kubectl = tmp_path / "bin" / "kubectl"
    kubectl.write_text(FAKE_KUBECTL.replace("ghcr.io/a/init:3", "ghcr.io/a/broken:9"))
    (tmp_path / "bad.json").write_text('{"Results": []}')
    result = _run(tmp_path, env=env)
    assert result.returncode == 2, result.stdout + result.stderr
    assert "ghcr.io/a/broken:9" in result.stderr


def test_scans_the_registry_image_not_a_local_copy(tmp_path: Path) -> None:
    """`--image-src remote` needs no Docker daemon and gives the same answer on any machine (#3054)."""
    _run(tmp_path)
    calls = (tmp_path / "trivy.args").read_text().splitlines()
    assert calls and all("--image-src remote" in call for call in calls)


# --- owner acceptance list (#3054 option C) ---------------------------------

ACCEPTED_FILE = ROOT / "docs" / "reference" / "accepted-image-findings.md"
HEADER = """# Accepted image findings

| Image | Finding | Package | Accepted | Review by | Why |
| --- | --- | --- | --- | --- | --- |
"""


def _accepted(tmp_path: Path, *rows: str) -> str:
    path = tmp_path / "accepted.md"
    path.write_text(HEADER + "".join(f"{row}\n" for row in rows))
    return str(path)


def test_accepted_findings_are_shown_and_do_not_fail(tmp_path: Path) -> None:
    accepted = _accepted(
        tmp_path,
        "| `ghcr.io/a/bad:2` | CVE-2026-0001 | libfoo | 2026-12-17 | 2999-12-31 | no fix yet (#3054) |",
        "| `ghcr.io/a/bad:2` | CVE-2026-0002 | libbar | 2026-12-17 | 2999-12-31 | no fix yet (#3054) |",
    )
    result = _run(tmp_path, "--accepted", accepted)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "CVE-2026-0001" in result.stdout and "accepted until 2999-12-31" in result.stdout
    assert "0 high or critical findings not accepted, 2 accepted" in result.stdout


def test_an_unaccepted_finding_still_fails(tmp_path: Path) -> None:
    accepted = _accepted(tmp_path, "| `ghcr.io/a/bad:2` | CVE-2026-0001 | libfoo | 2026-12-17 | 2999-12-31 | (#3054) |")
    result = _run(tmp_path, "--accepted", accepted)
    assert result.returncode == 1, result.stdout + result.stderr
    assert "1 high or critical findings not accepted, 1 accepted" in result.stdout


def test_an_acceptance_past_its_review_date_counts_as_open(tmp_path: Path) -> None:
    accepted = _accepted(
        tmp_path,
        "| `ghcr.io/a/bad:2` | CVE-2026-0001 | libfoo | 2000-01-01 | 2000-01-08 | (#3054) |",
        "| `ghcr.io/a/bad:2` | CVE-2026-0002 | libbar | 2026-12-17 | 2999-12-31 | (#3054) |",
    )
    result = _run(tmp_path, "--accepted", accepted)
    assert result.returncode == 1, result.stdout + result.stderr
    assert "acceptance expired 2000-01-08" in result.stdout


def test_an_acceptance_matches_only_its_own_image_package_and_finding(tmp_path: Path) -> None:
    accepted = _accepted(
        tmp_path,
        "| `ghcr.io/a/bad:3` | CVE-2026-0001 | libfoo | 2026-12-17 | 2999-12-31 | other tag (#3054) |",
        "| `ghcr.io/a/bad:2` | CVE-2026-0002 | libother | 2026-12-17 | 2999-12-31 | other package (#3054) |",
    )
    result = _run(tmp_path, "--accepted", accepted)
    assert result.returncode == 1
    assert "2 high or critical findings not accepted, 0 accepted" in result.stdout


def test_docker_hub_names_match_with_or_without_the_registry(tmp_path: Path) -> None:
    env = _stubs(tmp_path)
    kubectl = tmp_path / "bin" / "kubectl"
    kubectl.write_text(FAKE_KUBECTL.replace("ghcr.io/a/bad:2", "docker.io/alpine/bad:2"))
    accepted = _accepted(
        tmp_path,
        "| `alpine/bad:2` | CVE-2026-0001 | libfoo | 2026-12-17 | 2999-12-31 | (#3054) |",
        "| `alpine/bad:2` | CVE-2026-0002 | libbar | 2026-12-17 | 2999-12-31 | (#3054) |",
    )
    result = _run(tmp_path, "--accepted", accepted, env=env)
    assert result.returncode == 0, result.stdout + result.stderr


def test_an_entry_not_seen_in_the_run_is_reported(tmp_path: Path) -> None:
    accepted = _accepted(
        tmp_path, "| `ghcr.io/a/gone:1` | CVE-2026-0009 | libold | 2026-12-17 | 2999-12-31 | (#3054) |"
    )
    result = _run(tmp_path, "--accepted", accepted)
    assert "not seen in this run" in result.stderr and "ghcr.io/a/gone:1" in result.stderr


def test_a_malformed_row_is_an_error_not_ignored(tmp_path: Path) -> None:
    env = _stubs(tmp_path)
    for row in (
        "| `ghcr.io/a/bad:2` | CVE-2026-0001 | libfoo | 2026-12-17 | soon | (#3054) |",
        "| `ghcr.io/a/bad:2` | CVE-2026-0001 | libfoo | 2026-12-17 | 2999-12-31 | |",
        "| `ghcr.io/a/bad:2` | CVE-2026-0001 | 2026-12-17 | 2999-12-31 | (#3054) |",
    ):
        result = _run(tmp_path, "--accepted", _accepted(tmp_path, row), env=env)
        assert result.returncode == 2, row
        assert "bad row" in result.stderr, row


def _run_with_version(tmp_path: Path, row: str, image: str = "ghcr.io/a/bad:2") -> subprocess.CompletedProcess[str]:
    """One finding, in libfoo 1.2.3 of `image`, scanned against a list that holds only `row`."""
    tmp_path.mkdir(exist_ok=True)
    env = _stubs(tmp_path)
    kubectl = tmp_path / "bin" / "kubectl"
    kubectl.write_text(FAKE_KUBECTL.replace("ghcr.io/a/bad:2", image))
    trivy = tmp_path / "bin" / "trivy"
    trivy.write_text(FAKE_TRIVY.replace("*bad:2)", "*/bad*)"))
    finding = {"VulnerabilityID": "CVE-2026-0001", "Severity": "HIGH", "PkgName": "libfoo", "InstalledVersion": "1.2.3"}
    (tmp_path / "bad.json").write_text(json.dumps({"Results": [{"Vulnerabilities": [finding]}]}))
    return _run(tmp_path, "--accepted", _accepted(tmp_path, row), env=env)


def test_a_row_without_a_tag_covers_every_build_of_that_image(tmp_path: Path) -> None:
    """A golden-path image gets a new tag on each build, so its rows pin the package version instead (AC-BETA-06)."""
    row = "| `localhost:5000/a/bad` | CVE-2026-0001 | libfoo@1.2.3 | 2026-12-17 | 2999-12-31 | (#3220) |"
    digest = "@sha256:" + "a" * 64
    for number, suffix in enumerate((":sha-1", ":sha-2", digest, ":sha-3" + digest)):
        result = _run_with_version(tmp_path / str(number), row, "localhost:5000/a/bad" + suffix)
        assert result.returncode == 0, suffix + result.stdout + result.stderr
        assert "accepted until 2999-12-31" in result.stdout, suffix
        assert "not seen" not in result.stderr, suffix


def test_a_versioned_row_covers_only_that_version_and_image(tmp_path: Path) -> None:
    for number, (image, package) in enumerate(
        (
            ("ghcr.io/a/bad", "libfoo@1.2.4"),
            ("ghcr.io/a/bad:2", "libfoo@1.2.4"),
            ("ghcr.io/a/bad-two", "libfoo@1.2.3"),
            ("ghcr.io/a/bad", "libother@1.2.3"),
        )
    ):
        row = f"| `{image}` | CVE-2026-0001 | {package} | 2026-12-17 | 2999-12-31 | (#3220) |"
        result = _run_with_version(tmp_path / str(number), row)
        assert result.returncode == 1, row + result.stdout + result.stderr
        assert "1 high or critical findings not accepted, 0 accepted" in result.stdout, row


def test_a_row_without_a_tag_still_expires(tmp_path: Path) -> None:
    row = "| `ghcr.io/a/bad` | CVE-2026-0001 | libfoo@1.2.3 | 2000-01-01 | 2000-01-08 | (#3220) |"
    result = _run_with_version(tmp_path, row)
    assert result.returncode == 1, result.stdout + result.stderr
    assert "acceptance expired 2000-01-08" in result.stdout


def test_a_row_without_a_tag_or_a_version_is_an_error(tmp_path: Path) -> None:
    """It would accept the finding in every build and every package version."""
    for number, package in enumerate(("libfoo", "@scope/libfoo", "libfoo@")):
        row = f"| `ghcr.io/a/bad` | CVE-2026-0001 | {package} | 2026-12-17 | 2999-12-31 | (#3220) |"
        result = _run_with_version(tmp_path / str(number), row)
        assert result.returncode == 2, row
        assert "bad row" in result.stderr, row


def test_a_missing_acceptance_file_is_an_error(tmp_path: Path) -> None:
    result = _run(tmp_path, "--accepted", str(tmp_path / "nope.md"))
    assert result.returncode == 2
    assert "nope.md" in result.stderr


def test_the_repo_acceptance_list_is_well_formed() -> None:
    """Every row names an image, a finding, a package, two dates in order and a reason that links an issue."""
    rows = [
        [cell.strip() for cell in line.strip().strip("|").split("|")]
        for line in ACCEPTED_FILE.read_text().splitlines()
        if line.startswith("| `")
    ]
    assert rows, "the acceptance list has no entries"
    for image, finding, package, accepted, review_by, why in rows:
        assert image.startswith("`") and image.endswith("`"), image
        assert ":" in image or re.fullmatch(r".+@[\w.\-]+", package), (
            f"{image}: a row with no tag needs a package version"
        )
        assert re.fullmatch(r"(CVE|GHSA)-[\w-]+", finding), finding
        assert package, finding
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", accepted) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", review_by), finding
        assert accepted <= review_by, finding
        assert re.search(r"#\d+", why), f"{finding}: the reason must link the issue that holds the owner's acceptance"


def test_the_script_reads_the_repo_list_by_default() -> None:
    text = SCRIPT.read_text()
    assert "docs/reference/accepted-image-findings.md" in text


# --- the 0.4 rule: --release-gate (AC-BETA-06, #3554) ------------------------


def _run_gate(tmp_path: Path, image: str, *rows: str, gate: bool = True) -> subprocess.CompletedProcess[str]:
    """`image` has one critical finding (libfoo) and one high (libbar)."""
    tmp_path.mkdir(exist_ok=True)
    env = _stubs(tmp_path)
    kubectl = tmp_path / "bin" / "kubectl"
    kubectl.write_text(FAKE_KUBECTL.replace("ghcr.io/a/bad:2", image))
    args = ["--accepted", _accepted(tmp_path, *rows), *(["--release-gate"] if gate else [])]
    return _run(tmp_path, *args, env=env)


def test_release_gate_third_party_blocks_on_critical_only(tmp_path: Path) -> None:
    accepted = "| `ghcr.io/a/bad:2` | CVE-2026-0001 | libfoo | 2026-12-17 | 2999-12-31 | (#3054) |"
    result = _run_gate(tmp_path / "open", "ghcr.io/a/bad:2")
    assert result.returncode == 1, result.stdout + result.stderr
    assert "1 findings block the release, 1 high in third-party images do not, 0 accepted" in result.stdout

    result = _run_gate(tmp_path / "accepted", "ghcr.io/a/bad:2", accepted)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "0 findings block the release, 1 high in third-party images do not, 1 accepted" in result.stdout
    high = next(line for line in result.stdout.splitlines() if "CVE-2026-0002" in line)
    assert high.endswith("does not block"), "a finding that does not block is still shown"


def test_release_gate_images_fawkes_builds_block_on_high_too(tmp_path: Path) -> None:
    accepted = "CVE-2026-0001 | libfoo | 2026-12-17 | 2999-12-31 | (#3054) |"
    for number, owner in enumerate(("paruff", "ufawkes", "uFawkes")):
        image = f"ghcr.io/{owner}/bad:2"
        result = _run_gate(tmp_path / str(number), image, f"| `{image}` | {accepted}")
        assert result.returncode == 1, image + result.stdout + result.stderr
        assert "1 findings block the release, 0 high in third-party images do not, 1 accepted" in result.stdout, image


def test_release_gate_does_not_mistake_a_lookalike_for_our_image(tmp_path: Path) -> None:
    result = _run_gate(tmp_path, "ghcr.io/paruff-other/bad:2")
    assert "1 findings block the release, 1 high in third-party images do not" in result.stdout


def test_release_gate_an_expired_acceptance_blocks_only_what_the_rule_covers(tmp_path: Path) -> None:
    rows = [
        f"| `ghcr.io/a/bad:2` | {finding} | 2000-01-01 | 2000-01-08 | (#3054) |"
        for finding in ("CVE-2026-0001 | libfoo", "CVE-2026-0002 | libbar")
    ]
    result = _run_gate(tmp_path, "ghcr.io/a/bad:2", *rows)
    assert result.returncode == 1, result.stdout + result.stderr
    assert "1 findings block the release, 1 high in third-party images do not, 0 accepted" in result.stdout


def test_release_gate_reads_only_pods_that_have_not_finished(tmp_path: Path) -> None:
    selector = "--field-selector status.phase!=Succeeded,status.phase!=Failed"
    _run_gate(tmp_path / "gate", "ghcr.io/a/bad:2")
    assert selector in (tmp_path / "gate" / "kubectl.args").read_text()
    result = _run_gate(tmp_path / "all", "ghcr.io/a/bad:2", gate=False)
    assert "--field-selector" not in (tmp_path / "all" / "kubectl.args").read_text()
    assert "2 high or critical findings not accepted, 0 accepted" in result.stdout, "the default is unchanged"


def test_release_gate_an_unscannable_image_still_fails(tmp_path: Path) -> None:
    result = _run_gate(tmp_path, "ghcr.io/a/broken:9")
    assert result.returncode == 2, result.stdout + result.stderr
