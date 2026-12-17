"""The DevEx plane reports TechDocs and pipeline status, not only the catalog entry (#1950).

#1805 asks for a service's catalog entry, pipeline status and TechDocs to be viewable in
Backstage. Until TechDocs renders and a pipeline-status plugin exists (#1949) those checks
are PENDING: listed in the report, so the plane is not green, but they do not fail the
nightly unless DEVEX_PORTAL_GATE=1. A service that asks for TechDocs that do not render fails.
"""

import json
import os
import stat
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "validate-golden-path-devex.sh"

STUBS = {
    "gh": "#!/bin/sh\necho catalog-info.yaml\n",
    "kubectl": """#!/bin/sh
case "$*" in
  *port-forward*) exit 0 ;;
  *readyReplicas*) echo 2 ;;
  *"get secret"*) echo dG9rZW4= ;;
  *) exit 0 ;;
esac
""",
    # Writes the stub entity for catalog calls; answers TechDocs with $FAKE_TECHDOCS_CODE.
    "curl": """#!/bin/sh
out=/dev/null; url=""
while [ $# -gt 0 ]; do
  case "$1" in
    -o) out="$2"; shift 2 ;;
    -w|-H|--connect-timeout|--max-time) shift 2 ;;
    -*) shift ;;
    *) url="$1"; shift ;;
  esac
done
case "$url" in
  */api/catalog/entities/by-name/*) cp "$FAKE_ENTITY" "$out"; printf 200 ;;
  */api/techdocs/*) printf '%s' "$FAKE_TECHDOCS_CODE" ;;
  *) printf 200 ;;
esac
""",
}


def run_plane(tmp_path: Path, annotations: dict, techdocs_code: str = "200", gate: bool = False):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir(exist_ok=True)
    for name, body in STUBS.items():
        stub = bin_dir / name
        stub.write_text(body)
        stub.chmod(stub.stat().st_mode | stat.S_IEXEC)
    entity = tmp_path / "entity.json"
    entity.write_text(json.dumps({"metadata": {"name": "python-fawkes-path", "annotations": annotations}}))
    env = {
        **os.environ,
        "PATH": f"{bin_dir}:{os.environ['PATH']}",
        "FAKE_ENTITY": str(entity),
        "FAKE_TECHDOCS_CODE": techdocs_code,
        "TMPDIR": str(tmp_path),
    }
    env.pop("DEVEX_PORTAL_GATE", None)
    if gate:
        env["DEVEX_PORTAL_GATE"] = "1"
    proc = subprocess.run(
        ["bash", str(SCRIPT)], check=False, cwd=tmp_path, env=env, capture_output=True, text=True, timeout=60
    )
    report = json.loads(next((tmp_path / "reports").glob("golden-path-devex-*validation-*.json")).read_text())
    results = {r["name"]: r["status"] for r in report["results"]}
    return proc, report, results


def test_portal_checks_without_techdocs_are_pending_and_do_not_fail_the_plane(tmp_path: Path) -> None:
    proc, report, results = run_plane(tmp_path, annotations={})
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert results["TechDocs Viewable"] == "PENDING"
    assert results["Pipeline Status Viewable"] == "PENDING"
    assert report["summary"]["pending"] == 2
    assert report["summary"]["passed"] < report["summary"]["total"], "the status page must not show the plane green"


def test_the_gate_turns_pending_portal_checks_into_a_failure(tmp_path: Path) -> None:
    proc, _, _ = run_plane(tmp_path, annotations={}, gate=True)
    assert proc.returncode == 1


def test_techdocs_that_render_pass(tmp_path: Path) -> None:
    proc, _, results = run_plane(tmp_path, annotations={"backstage.io/techdocs-ref": "dir:."})
    assert results["TechDocs Viewable"] == "PASS", proc.stdout


@pytest.mark.parametrize("code", ["404", "500"])
def test_techdocs_requested_but_not_rendered_fails(tmp_path: Path, code: str) -> None:
    proc, _, results = run_plane(tmp_path, annotations={"backstage.io/techdocs-ref": "dir:."}, techdocs_code=code)
    assert results["TechDocs Viewable"] == "FAIL"
    assert proc.returncode == 1


@pytest.mark.parametrize("code", ["401", "403"])
def test_a_token_that_cannot_read_techdocs_is_pending_not_passed(tmp_path: Path, code: str) -> None:
    proc, _, results = run_plane(tmp_path, annotations={"backstage.io/techdocs-ref": "dir:."}, techdocs_code=code)
    assert results["TechDocs Viewable"] == "PENDING"
    assert "techdocs" in proc.stdout.lower() and "token" in proc.stdout.lower()


@pytest.mark.parametrize("code", ["401", "403"])
def test_unreadable_techdocs_are_backed_by_a_docs_source_check(tmp_path: Path, code: str) -> None:
    """#2992 option C: while the plane token cannot read TechDocs, check the docs source exists.

    The viewable check stays PENDING: the source check says the docs can be built, not that
    Backstage shows them.
    """
    _, _, results = run_plane(tmp_path, annotations={"backstage.io/techdocs-ref": "dir:."}, techdocs_code=code)
    assert results["TechDocs Viewable"] == "PENDING"
    assert results["TechDocs Source"] == "PASS"
