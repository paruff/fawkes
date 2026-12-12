"""A release tag is only worth pinning if it is adoptable (ADR-044, #2353).

release-verify.yml runs on every vX.Y.Z tag and fails when the tagged tree cannot be
consumed from an adopter's repos: not on main, the ApplicationSets do not pin, or the
bootstrap does not build. It publishes nothing: the tag itself is the release.
"""

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / ".github/workflows/release-verify.yml"


def _doc() -> dict:
    return yaml.safe_load(WORKFLOW.read_text())


def _on(doc: dict) -> dict:
    return doc.get("on") or doc[True]  # PyYAML reads a bare `on:` key as True


def _runs() -> str:
    return "\n".join(s.get("run", "") for j in _doc()["jobs"].values() for s in j["steps"])


def test_runs_on_release_tags_and_never_on_pull_requests() -> None:
    on = _on(_doc())
    assert on["push"]["tags"] == ["v*.*.*"]
    assert "pull_request" not in on and "pull_request_target" not in on


def test_token_is_read_only() -> None:
    assert _doc()["permissions"] == {"contents": "read"}


def test_every_job_has_a_timeout_and_dora_timestamps() -> None:
    for name, job in _doc()["jobs"].items():
        assert job.get("timeout-minutes"), name
        text = yaml.safe_dump(job["steps"])
        assert "job-start" in text and "job-finish" in text, name
        assert "github.sha" in text, f"{name} must log the commit SHA"


def test_actions_are_pinned_to_a_commit() -> None:
    for job in _doc()["jobs"].values():
        for step in job["steps"]:
            if "uses" in step:
                assert re.search(r"@[0-9a-f]{40}\b", step["uses"]), step["uses"]


def test_tag_must_be_reachable_from_main() -> None:
    assert "merge-base --is-ancestor" in _runs()


def test_runs_the_pinning_tests_and_builds_the_bootstrap() -> None:
    runs = _runs()
    assert "tests/unit/test_release_pinning.py" in runs
    assert "kubectl kustomize platform/bootstrap" in runs


def test_nothing_is_published_or_pushed() -> None:
    text = WORKFLOW.read_text()
    for forbidden in ("docker push", "helm push", "gh release", "git push", "terraform apply"):
        assert forbidden not in text, forbidden
