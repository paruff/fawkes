"""The ApplicationSet controller gets CPU and memory requests and limits, like every other Argo CD component (#2721)."""

from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
VALUES = ("infra/terraform/argocd/values.yaml", "infra/terraform/modules/argocd-helm/values.yaml")


def resources(path: str) -> dict:
    return (yaml.safe_load((REPO_ROOT / path).read_text()).get("applicationSet") or {}).get("resources") or {}


@pytest.mark.parametrize("path", VALUES)
def test_applicationset_controller_has_requests_and_limits(path: str) -> None:
    found = resources(path)
    for kind in ("requests", "limits"):
        assert set(found.get(kind) or {}) >= {"cpu", "memory"}, (
            f"{path}: applicationSet.resources.{kind} needs cpu and memory"
        )


def test_both_values_files_agree() -> None:
    assert resources(VALUES[0]) == resources(VALUES[1])
