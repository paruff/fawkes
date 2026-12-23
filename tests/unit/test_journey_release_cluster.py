"""The infra_from_releases journey reads the release-built cluster (#3418, owner's option 1).

Verify Release Cluster builds AKS and Fawkes from a tag, then runs this journey after its Synced and Healthy step.
release_cluster.py reads what Argo CD reports; here it reads Argo CD's JSON as kubectl would print it.
"""

import importlib.util
import json
from pathlib import Path

import pytest

JOURNEYS = Path(__file__).resolve().parents[2] / "tests" / "acceptance" / "member_journeys"
_spec = importlib.util.spec_from_file_location("release_cluster", JOURNEYS / "release_cluster.py")
assert _spec is not None and _spec.loader is not None
rc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rc)


def appset(*revisions: str) -> dict:
    return {
        "items": [
            {
                "metadata": {"name": f"set-{i}"},
                "spec": {
                    "generators": [
                        {
                            "matrix": {
                                "generators": [
                                    {"list": {"elements": [{"fawkesRevision": rev}]}},
                                    {"git": {"repoURL": "https://github.com/paruff/fawkes.git"}},
                                ]
                            }
                        }
                    ]
                },
            }
            for i, rev in enumerate(revisions)
        ]
    }


def app(name: str, repo: str, revision: str, sync: str = "Synced", health: str = "Healthy") -> dict:
    return {
        "metadata": {"name": name},
        "spec": {"source": {"repoURL": repo, "targetRevision": revision}},
        "status": {"sync": {"status": sync}, "health": {"status": health}},
    }


FAWKES = "https://github.com/paruff/fawkes.git"
CHART = "https://prometheus-community.github.io/helm-charts"


def test_reads_the_revision_every_applicationset_builds_from() -> None:
    assert rc.fawkes_revisions(appset("v0.6.2", "v0.6.2")) == {"v0.6.2"}
    assert rc.fawkes_revisions(appset("v0.6.2", "HEAD")) == {"v0.6.2", "HEAD"}


def test_names_fawkes_sourced_applications_off_the_tag_and_ignores_charts() -> None:
    apps = {
        "items": [
            app("journeys", FAWKES, "v0.6.2"),
            app("drifted", "https://github.com/uFawkes/fawkes", "main"),
            app("prometheus", CHART, "84.1.0"),
        ]
    }
    assert rc.off_the_tag(apps, "v0.6.2") == ["drifted"]


def test_names_applications_that_are_not_synced_and_healthy() -> None:
    apps = {
        "items": [
            app("ok", CHART, "1.0.0"),
            app("progressing", CHART, "1.0.0", health="Progressing"),
            app("outofsync", CHART, "1.0.0", sync="OutOfSync"),
        ]
    }
    assert rc.not_running(apps) == ["outofsync", "progressing"]


def test_an_empty_list_is_not_a_running_platform() -> None:
    with pytest.raises(AssertionError, match="no Argo CD applications"):
        rc.assert_running({"items": []})


def test_reads_argo_cd_through_kubectl(monkeypatch) -> None:
    calls = []

    def fake_run(args, **kwargs):
        calls.append(args)

        class Done:
            returncode = 0
            stdout = json.dumps(appset("v0.6.2"))
            stderr = ""

        return Done()

    monkeypatch.setattr(rc.subprocess, "run", fake_run)
    assert rc.kubectl_json("applicationsets") == appset("v0.6.2")
    assert calls == [["kubectl", "-n", "argocd", "get", "applicationsets", "-o", "json"]]
