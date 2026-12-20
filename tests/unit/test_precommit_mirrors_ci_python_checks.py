"""The local hooks run the same mypy and pylint over tests/unit that CI does (#3291).

CI's "Python Lint & Test" job type-checks and lints tests/unit. The older mypy hook skips tests, and there was no pylint hook,
so an error in a test file passed every local gate and failed only on the pull request.
"""

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
CONFIG = yaml.safe_load((ROOT / ".pre-commit-config.yaml").read_text())
CI = (ROOT / ".github/workflows/code-quality.yml").read_text()
SAMPLE = "tests/unit/test_example.py"


def _hook(hook_id: str) -> dict:
    found = [h for repo in CONFIG["repos"] for h in repo["hooks"] if h["id"] == hook_id]
    assert len(found) == 1, f"expected one hook {hook_id!r}, found {len(found)}"
    return found[0]


def _pin(package: str) -> str:
    for line in (ROOT / "requirements-dev.txt").read_text().splitlines():
        if line.startswith(f"{package}=="):
            return line.strip()
    raise AssertionError(f"{package} is not pinned in requirements-dev.txt")


def _ci_command(tool: str) -> list[str]:
    (line,) = re.findall(rf"run: ({tool} .*tests/unit/)\s*$", CI, re.MULTILINE)
    return line.split()


def _runs_on_test_files(hook: dict) -> bool:
    return bool(re.search(hook["files"], SAMPLE)) and not re.search(hook.get("exclude", "a^"), SAMPLE)


def test_mypy_runs_on_test_files_with_the_same_flags_and_version_as_ci() -> None:
    hook = _hook("mypy-tests")
    assert _runs_on_test_files(hook)
    flags = [a for a in _ci_command("mypy") if a.startswith("--")]
    assert all(f in hook["args"] for f in flags), (flags, hook["args"])
    assert hook["entry"].endswith("run-test-linter.sh mypy")
    _pin("mypy")  # CI installs this pin from requirements-dev.txt; the hook uses the same venv


def test_pylint_runs_on_test_files_with_the_same_flags_and_version_as_ci() -> None:
    hook = _hook("pylint-tests")
    assert _runs_on_test_files(hook)
    flags = [a for a in _ci_command("pylint") if a.startswith("--")]
    assert all(f in hook["args"] for f in flags), (flags, hook["args"])
    assert hook["entry"].endswith("run-test-linter.sh pylint")
    _pin("pylint")


def test_the_runner_script_exists_and_is_executable() -> None:
    script = ROOT / "tests/hooks/run-test-linter.sh"
    assert script.is_file() and script.stat().st_mode & 0o111


def test_both_hooks_are_listed_as_local_only_because_code_quality_runs_the_same_commands() -> None:
    """Like pytest-unit: the parity check wants a reason for a hook CI's pre-commit job does not run, and CI does run these."""
    listed = {e["id"]: e["reason"] for e in yaml.safe_load((ROOT / ".shift-left.yml").read_text())["local-only"]}
    for hook_id in ("mypy-tests", "pylint-tests"):
        assert "code-quality.yml" in listed.get(hook_id, ""), hook_id
