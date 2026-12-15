"""The devportal check finds a repo's PipelineRun by its app-repo param, not by the run's name (#2354).

The scaffolded trigger names every run `scaffolded-fawkes-path-<id>`, so the service name is not in it.
"""

import os
import stat
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "validate-golden-path-devportal.sh"

# Like the cluster: the run is named scaffolded-fawkes-path-x, so its name never holds the service; its
# app-repo param does. `-o name` prints names, anything else prints the params. gh and curl succeed.
KUBECTL = """#!/bin/sh
case "$*" in
  *"-o name"*) echo "pipelinerun.tekton.dev/scaffolded-fawkes-path-x" ;;
  *) printf "revision=abc\\napp-repo=%s\\n" "$STUB_APP_REPO" ;;
esac
"""
OK = "#!/bin/sh\nexit 0\n"


def _run(tmp_path: Path, run_app_repo: str) -> subprocess.CompletedProcess[str]:
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    for name, body in (("kubectl", KUBECTL), ("gh", OK), ("curl", OK)):
        path = bin_dir / name
        path.write_text(body)
        path.chmod(path.stat().st_mode | stat.S_IEXEC)
    env = dict(os.environ, PATH=f"{bin_dir}:{os.environ['PATH']}", STUB_APP_REPO=run_app_repo)
    return subprocess.run(
        ["bash", str(SCRIPT), "--repo", "paruff/beta-check-fawkes-path"],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


def test_a_run_whose_app_repo_matches_passes_whatever_its_name(tmp_path: Path) -> None:
    result = _run(tmp_path, "paruff/beta-check-fawkes-path")
    assert result.returncode == 0, result.stdout + result.stderr
    assert "[PASS] PipelineRun for beta-check-fawkes-path in fawkes" in result.stdout


def test_a_run_for_another_repo_does_not_pass(tmp_path: Path) -> None:
    result = _run(tmp_path, "paruff/python-fawkes-path")
    assert result.returncode == 1, result.stdout + result.stderr
    assert "[FAIL] PipelineRun for beta-check-fawkes-path in fawkes" in result.stdout


def test_a_longer_repo_name_does_not_match_by_substring(tmp_path: Path) -> None:
    result = _run(tmp_path, "paruff/beta-check-fawkes-path-gitops")
    assert result.returncode == 1, result.stdout + result.stderr


# The component's catalog name is the one in the repo's catalog-info.yaml, which need not be the repo name.
GH = """#!/bin/sh
case "$*" in
  *".content"*) printf 'apiVersion: backstage.io/v1alpha1\\nkind: Component\\nmetadata:\\n  name: beta-check\\n' | base64 ;;
  *) exit 0 ;;
esac
"""
CURL = """#!/bin/sh
echo "$*" >> "$STUB_DIR/curl.args"
"""


def test_the_catalog_lookup_uses_the_name_in_catalog_info(tmp_path: Path) -> None:
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    for name, body in (("kubectl", KUBECTL), ("gh", GH), ("curl", CURL.replace("\\\\n", "\\n"))):
        path = bin_dir / name
        path.write_text(body)
        path.chmod(path.stat().st_mode | stat.S_IEXEC)
    env = dict(
        os.environ,
        PATH=f"{bin_dir}:{os.environ['PATH']}",
        STUB_APP_REPO="paruff/beta-check-fawkes-path",
        STUB_DIR=str(tmp_path),
    )
    result = subprocess.run(
        ["bash", str(SCRIPT), "--repo", "paruff/beta-check-fawkes-path"],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert (tmp_path / "curl.args").read_text().strip().endswith("/component/default/beta-check")
