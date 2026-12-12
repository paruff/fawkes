"""The security plane's placeholder check finishes whether or not it finds a placeholder (#2908).

The script runs under `set -euo pipefail`. `grep -rl` exits 1 when nothing matches, so a
pipeline built on it failed the assignment and ended the script silently: with no
CHANGE_ME_* left (#1797) the plane never reached its report, and every nightly run was red.
"""

import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "validate-golden-path-security.sh"


def check_function() -> str:
    """The script's check_no_placeholder_credentials function, as bash source."""
    match = re.search(
        r"^check_no_placeholder_credentials\(\) \{\n.*?^\}\n", SCRIPT.read_text(), re.MULTILINE | re.DOTALL
    )
    assert match, "check_no_placeholder_credentials not found"
    return match.group(0)


def run_check(workdir: Path) -> subprocess.CompletedProcess[str]:
    """Run the check the way the script does, with record_test printing its verdict."""
    program = (
        "set -euo pipefail\n"
        'log_info() { :; }\nrecord_test() { echo "$2: $3"; }\n'
        + check_function()
        + "check_no_placeholder_credentials\necho finished\n"
    )
    return subprocess.run(["bash", "-c", program], cwd=workdir, capture_output=True, text=True, check=False)


def test_no_placeholder_is_a_pass_and_the_script_goes_on(tmp_path: Path) -> None:
    (tmp_path / "platform" / "apps" / "demo").mkdir(parents=True)
    (tmp_path / "platform" / "apps" / "demo" / "app.yaml").write_text("image: demo:1.0.0\n")
    result = run_check(tmp_path)
    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == ["PASS: No CHANGE_ME_* placeholders found in platform/apps/", "finished"]


def test_a_placeholder_is_a_failure_and_the_script_goes_on(tmp_path: Path) -> None:
    (tmp_path / "platform" / "apps" / "demo").mkdir(parents=True)
    (tmp_path / "platform" / "apps" / "demo" / "app.yaml").write_text("value: CHANGE_ME_DB\n")
    result = run_check(tmp_path)
    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == [
        "FAIL: 1 file(s) under platform/apps/ still contain CHANGE_ME_* placeholders",
        "finished",
    ]


def test_an_unreadable_tree_is_a_failure_not_a_pass(tmp_path: Path) -> None:
    # grep exits 2 when platform/apps/ is missing; that must not read as "no placeholders".
    result = run_check(tmp_path)
    assert result.returncode == 0, result.stderr
    assert result.stdout.startswith("FAIL: "), result.stdout
