"""The golden-path planes name their service through one variable (#2992).

validate-golden-path-*.sh hard-coded python-fawkes-path, so golden-path-verification could not check the Java or
Node.js golden paths. scripts/lib/golden-path-service.sh derives every name from GOLDEN_PATH_SERVICE and defaults to
Python, so a run with no variable behaves as before.
"""

import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
HELPER = ROOT / "scripts" / "lib" / "golden-path-service.sh"
CONVERTED = ["gitops", "devex", "observability", "pipeline", "resources", "security"]


def _derive(service: str | None) -> dict[str, str]:
    env = {"PATH": "/usr/bin:/bin"}
    if service is not None:
        env["GOLDEN_PATH_SERVICE"] = service
    script = (
        f'source "{HELPER}"; '
        'echo "service=$GOLDEN_PATH_SERVICE"; echo "app_repo=$GP_APP_REPO"; '
        'echo "gitops_repo=$GP_GITOPS_REPO"; echo "image=$GP_IMAGE_REPO"'
    )
    out = subprocess.run(["bash", "-c", script], env=env, capture_output=True, text=True, check=True).stdout
    return dict(line.split("=", 1) for line in out.splitlines())


def test_the_helper_exists() -> None:
    assert HELPER.is_file(), "scripts/lib/golden-path-service.sh is missing"


def test_no_variable_means_python() -> None:
    assert _derive(None) == {
        "service": "python-fawkes-path",
        "app_repo": "uFawkes/python-fawkes-path",
        "gitops_repo": "uFawkes/python-fawkes-path-gitops",
        "image": "ghcr.io/paruff/python-fawkes-path",
    }


@pytest.mark.parametrize("service", ["java-fawkes-path", "nodejs-fawkes-path"])
def test_every_name_follows_the_service(service: str) -> None:
    assert _derive(service) == {
        "service": service,
        "app_repo": f"uFawkes/{service}",
        "gitops_repo": f"uFawkes/{service}-gitops",
        "image": f"ghcr.io/paruff/{service}",
    }


@pytest.mark.parametrize("plane", CONVERTED)
def test_converted_planes_name_no_service_in_code(plane: str) -> None:
    script = ROOT / "scripts" / f"validate-golden-path-{plane}.sh"
    text = script.read_text()
    assert 'golden-path-service.sh"' in text, f"{script.name} does not source the helper"
    code = [ln for ln in text.splitlines() if "python-fawkes-path" in ln and not ln.lstrip().startswith("#")]
    assert not code, f"{script.name} still hard-codes python-fawkes-path: {code}"


@pytest.mark.parametrize(
    ("service", "lint_task"),
    [
        (None, "lint-and-test"),
        ("java-fawkes-path", "lint-and-test-java"),
        ("nodejs-fawkes-path", "lint-and-test-nodejs"),
    ],
)
def test_helper_names_the_lint_task_for_the_language(service: str | None, lint_task: str) -> None:
    env = {"PATH": "/usr/bin:/bin"}
    if service:
        env["GOLDEN_PATH_SERVICE"] = service
    out = subprocess.run(
        ["bash", "-c", f'source "{HELPER}"; echo "$GP_LINT_TASK"; echo "$GP_PIPELINE_NAME"'],
        env=env,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.split()
    assert out == [lint_task, "python-fawkes-path-pipeline"]


@pytest.mark.parametrize("service", [None, "java-fawkes-path", "nodejs-fawkes-path"])
def test_sourcing_the_helper_succeeds_under_set_e_for_every_service(service: str | None) -> None:
    """The planes `set -euo pipefail` and then source the helper, so its last command must succeed (#2992)."""
    env = {"PATH": "/usr/bin:/bin"}
    if service:
        env["GOLDEN_PATH_SERVICE"] = service
    result = subprocess.run(
        ["bash", "-c", f'set -euo pipefail; source "{HELPER}"; echo reached'],
        check=False,
        env=env,
        capture_output=True,
        text=True,
    )
    assert (result.returncode, result.stdout.strip()) == (0, "reached"), result.stderr
