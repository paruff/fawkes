"""Workloads on Fawkes's own images run only on amd64 nodes (ADR-041).

The images in ghcr.io/paruff are built for amd64 only. On k3s-lan the control plane is an
arm64 Mac mini, so an unpinned workload can land there and never pull its image.
"""

from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
WORKLOADS = {"Deployment", "StatefulSet", "Rollout"}
OWN_IMAGES = "ghcr.io/paruff/"


def own_image_workloads() -> list[tuple[str, dict]]:
    """Every workload manifest in the repo that runs one of Fawkes's own images."""
    found = []
    files = list((ROOT / "platform" / "apps").rglob("*.yaml")) + list((ROOT / "services").glob("*/k8s/*.yaml"))
    for path in files:
        try:
            docs = list(yaml.safe_load_all(path.read_text()))
        except yaml.YAMLError:
            continue  # Helm templates and other non-plain YAML are not workload manifests
        for doc in docs:
            if not isinstance(doc, dict) or doc.get("kind") not in WORKLOADS:
                continue
            pod = doc["spec"]["template"]["spec"]
            if any(c.get("image", "").startswith(OWN_IMAGES) for c in pod.get("containers", [])):
                found.append((f"{path.relative_to(ROOT)}:{doc['metadata']['name']}", pod))
    return found


def test_some_workloads_are_found() -> None:
    assert len(own_image_workloads()) >= 3


@pytest.mark.parametrize(("where", "pod"), own_image_workloads(), ids=lambda v: v if isinstance(v, str) else "")
def test_own_image_workload_is_pinned_to_amd64(where: str, pod: dict) -> None:
    assert (pod.get("nodeSelector") or {}).get("kubernetes.io/arch") == "amd64", where
