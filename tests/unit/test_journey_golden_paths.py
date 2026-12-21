"""tests/acceptance/member_journeys/golden_paths.py: the template and reference layouts, and the GitOps plane call.

No cluster and no GitHub: a fake GitHub API and a fake plane script.
"""

from __future__ import annotations

import importlib.util
import json
import sys
import threading
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

MODULE = Path(__file__).resolve().parents[1] / "acceptance" / "member_journeys" / "golden_paths.py"
_spec = importlib.util.spec_from_file_location("golden_paths", MODULE)
assert _spec is not None and _spec.loader is not None
golden_paths = importlib.util.module_from_spec(_spec)
sys.modules["golden_paths"] = golden_paths
_spec.loader.exec_module(golden_paths)


class FakeGitHub(BaseHTTPRequestHandler):
    tree: dict = {}
    auth: list[str | None] = []

    def log_message(self, *args: object) -> None:
        pass

    def do_GET(self) -> None:
        FakeGitHub.auth.append(self.headers.get("Authorization"))
        if self.path != "/repos/paruff/python-fawkes-path/git/trees/HEAD?recursive=1":
            self.send_response(404)
            self.end_headers()
            return
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(FakeGitHub.tree).encode())


@pytest.fixture
def api() -> Iterator[str]:
    FakeGitHub.auth = []
    server = HTTPServer(("127.0.0.1", 0), FakeGitHub)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()


def _tree(*blobs: str, truncated: bool = False) -> dict:
    items = [{"path": p, "type": "blob"} for p in blobs] + [{"path": "app", "type": "tree"}]
    return {"tree": items, "truncated": truncated}


def test_template_files_are_the_skeleton_files(tmp_path: Path) -> None:
    skeleton = tmp_path / "python-service" / "skeleton"
    (skeleton / "app").mkdir(parents=True)
    (skeleton / "app" / "main.py").write_text("")
    (skeleton / "README.md").write_text("")
    (tmp_path / "python-service" / "template.yaml").write_text("")
    assert golden_paths.template_files("python-service", tmp_path) == {"app/main.py", "README.md"}


def test_an_unknown_template_is_an_error_not_an_empty_layout(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        golden_paths.template_files("cobol-service", tmp_path)


def test_every_real_template_has_files() -> None:
    for template in ("python-service", "java-service", "nodejs-service"):
        assert golden_paths.template_files(template), template


def test_repo_files_are_the_blobs_of_the_default_branch(api: str) -> None:
    FakeGitHub.tree = _tree("app/main.py", "README.md")
    assert golden_paths.repo_files("paruff/python-fawkes-path", api=api, token="t") == {"app/main.py", "README.md"}
    assert FakeGitHub.auth == ["Bearer t"]


def test_repo_files_reads_without_a_token(api: str) -> None:
    FakeGitHub.tree = _tree("README.md")
    golden_paths.repo_files("paruff/python-fawkes-path", api=api)
    assert FakeGitHub.auth == [None]


def test_a_truncated_tree_is_an_error_not_a_partial_layout(api: str) -> None:
    FakeGitHub.tree = _tree("README.md", truncated=True)
    with pytest.raises(RuntimeError, match="too large"):
        golden_paths.repo_files("paruff/python-fawkes-path", api=api)


def test_a_missing_repository_is_an_error(api: str) -> None:
    with pytest.raises(Exception, match="404"):
        golden_paths.repo_files("paruff/no-such-path", api=api)


def test_missing_from_reference_lists_only_what_the_reference_lacks() -> None:
    template = {"app/main.py", "README.md", "score.yaml"}
    reference = {"app/main.py", "README.md", "extra.txt"}
    assert golden_paths.missing_from_reference(template, reference) == ["score.yaml"]
    assert golden_paths.missing_from_reference(template, template | {"more.py"}) == []


def test_production_is_the_prod_namespace() -> None:
    assert golden_paths.ENVIRONMENTS == {"staging": "staging", "production": "prod"}


def test_gitops_plane_runs_the_plane_for_the_service_and_namespace(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    script = tmp_path / "scripts" / "validate-golden-path-gitops.sh"
    script.parent.mkdir()
    script.write_text('echo "$GOLDEN_PATH_SERVICE $*"; exit 3\n')
    monkeypatch.setattr(golden_paths, "ROOT", tmp_path)
    result = golden_paths.gitops_plane("java-fawkes-path", "prod")
    assert result.stdout.strip() == "java-fawkes-path --namespace prod"
    assert result.returncode == 3
