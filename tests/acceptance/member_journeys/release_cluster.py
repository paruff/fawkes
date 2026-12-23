"""Read the release-built cluster for infra_from_releases.feature (AC-BETA-03, #3418).

Verify Release Cluster builds AKS and Fawkes from a tag and runs this journey after its Synced and Healthy step,
with the cluster's kubeconfig. Read-only: it asks Argo CD what it built from and what is running.
"""

from __future__ import annotations

import json
import subprocess
from typing import Any


def _is_fawkes_repo(url: str) -> bool:
    """The Fawkes repository under either owner: the ApplicationSets still name the old one, GitHub redirects it."""
    owner_and_name = url.removesuffix(".git").removeprefix("https://github.com/")
    return owner_and_name != url and owner_and_name.split("/")[-1] == "fawkes" and owner_and_name.count("/") == 1


def kubectl_json(kind: str) -> dict:
    result = subprocess.run(
        ["kubectl", "-n", "argocd", "get", kind, "-o", "json"], capture_output=True, text=True, check=False
    )
    assert result.returncode == 0, f"kubectl get {kind}: {result.stderr.strip()}"
    return json.loads(result.stdout)


def _find(node: Any, key: str) -> list[Any]:
    if isinstance(node, dict):
        return [v for k, v in node.items() if k == key] + [x for v in node.values() for x in _find(v, key)]
    if isinstance(node, list):
        return [x for v in node for x in _find(v, key)]
    return []


def fawkes_revisions(applicationsets: dict) -> set[str]:
    """The fawkesRevision every ApplicationSet's generators build from."""
    return {
        rev for item in applicationsets["items"] for rev in _find(item["spec"].get("generators", []), "fawkesRevision")
    }


def off_the_tag(applications: dict, tag: str) -> list[str]:
    """Applications whose source is the Fawkes repository but not the tag. Chart sources keep their own versions."""
    off = []
    for item in applications["items"]:
        source = item["spec"].get("source", {})
        if _is_fawkes_repo(source.get("repoURL", "")) and source.get("targetRevision") != tag:
            off.append(item["metadata"]["name"])
    return sorted(off)


def not_running(applications: dict) -> list[str]:
    bad = []
    for item in applications["items"]:
        status = item.get("status", {})
        if (status.get("sync", {}).get("status"), status.get("health", {}).get("status")) != ("Synced", "Healthy"):
            bad.append(item["metadata"]["name"])
    return sorted(bad)


def assert_running(applications: dict) -> None:
    assert applications["items"], "no Argo CD applications on the cluster"
    bad = not_running(applications)
    assert not bad, f"{len(bad)} applications are not Synced and Healthy: {', '.join(bad)}"
